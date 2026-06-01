<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue"
import { RouterLink, useRoute, useRouter } from "vue-router"
import { AlertCircle, CheckCircle2, Clock3, FileUp, Loader2, RefreshCw, Sparkles, Trash2, XCircle } from "lucide-vue-next"
import PolloShell from "@/components/pollo/PolloShell.vue"
import PolloComposer from "@/components/pollo/PolloComposer.vue"
import ResultRenderer from "@/components/ResultRenderer/ResultRenderer.vue"
import { ApiBusinessError } from "@/api/client"
import { createTask, deleteTask, fetchTasks, regenerateTask } from "@/api/taskApi"
import { fetchToolByCode, fetchTools } from "@/api/toolApi"
import type { CreateTaskResponse, TaskDetail, TaskStatus, ToolDetail, ToolSummary } from "@/api/types"
import {
  creatorModeForTool,
  resolveCreatorTask,
  selectDefaultTool,
  type CreatorMode,
  type PolloComposerState,
} from "@/adapters/creatorAdapter"
import { useAuthStore } from "@/store/authStore"
import { confirmDelete } from "@/composables/useConfirmDelete"
import type { AssetPreviewItem } from "@/types/assetPreview"
import { consumeCreatePendingAsset } from "@/utils/assetReplay"
import {
  buildCreateTimelineItems,
  CREATE_TOOL_MODES,
  type CreateTimelineItem,
} from "@/utils/createTimeline"
import { randomUUID } from "@/utils/randomUUID"
import { buildTaskResultBlocks } from "@/utils/taskResultBlocks"
import { taskProgressMessage, taskStatusViewKind } from "@/utils/taskStatusLabels"

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const tools = ref<ToolSummary[]>([])
const tasks = ref<TaskDetail[]>([])
const selectedMode = ref<CreatorMode>("video")
const selectedToolCode = ref("")
const selectedToolDetail = ref<ToolDetail | null>(null)
const advancedParams = ref<Record<string, unknown>>({})
const lastComposerState = ref<PolloComposerState | null>(null)
const pendingAssetReplay = ref<AssetPreviewItem | null>(null)
const initialPrompt = ref("")
const initialRatio = ref<string | null>(null)
const initialDurationSeconds = ref<number | null>(null)
const initialQuality = ref<string | null>(null)
const initialOutputCount = ref<number | null>(null)
const initialUploadedAssetUrl = ref<string | null>(null)
const initialUploadedAssetName = ref("")
const loading = ref(false)
const tasksLoading = ref(false)
const detailLoading = ref(false)
const submitting = ref(false)
const regeneratingTaskIds = ref<Set<number>>(new Set())
const deletingTaskIds = ref<Set<number>>(new Set())
const error = ref("")
const notice = ref("")
const ACTIVE_TASK_STATUSES = new Set<TaskStatus>(["CREATED", "QUEUED", "PROCESSING", "RETRYING"])
const timelinePollTimer = ref<ReturnType<typeof window.setInterval> | null>(null)
const composerCondensed = ref(false)
const bottomSentinelRef = ref<HTMLElement | null>(null)
const timelineScrollTimers: Array<ReturnType<typeof window.setTimeout>> = []

const createModeOptions = computed(() =>
  CREATE_TOOL_MODES.map((mode) => ({
    key: mode.key === "digitalHuman" ? "digitalHuman" : mode.key,
    label: mode.label,
  })) as Array<{ key: CreatorMode; label: string }>,
)

const emptyComposerState = computed<PolloComposerState>(() => ({
  mode: selectedMode.value,
  prompt: "",
}))

const selectedSummary = computed(() => tools.value.find((tool) => tool.toolCode === selectedToolCode.value) || null)
const resolvedPreview = computed(() =>
  selectedToolDetail.value
    ? resolveCreatorTask(lastComposerState.value || emptyComposerState.value, selectedToolDetail.value, advancedParams.value)
    : null,
)
const costLabel = computed(() => {
  const cost = selectedSummary.value?.estimatedCreditCost
  return cost ? `生成 ${cost}` : "生成"
})
const timelineItems = computed(() => buildCreateTimelineItems(tasks.value, tools.value))
const hasActiveTimelineTasks = computed(() => tasks.value.some((task) => ACTIVE_TASK_STATUSES.has(task.status)))

function routeStringParam(name: string): string | undefined {
  const value = route.query[name]
  if (typeof value === "string") return value
  if (Array.isArray(value)) return typeof value[0] === "string" ? value[0] : undefined
  return undefined
}

function routeNumberParam(name: string): number | null {
  const value = routeStringParam(name)
  if (!value) return null
  const parsed = Number(value)
  return Number.isFinite(parsed) ? parsed : null
}

function sourcePostIdFromRoute(): number | undefined {
  const value = routeStringParam("sourcePost")
  if (!value) return undefined
  const id = Number(value)
  return Number.isFinite(id) ? id : undefined
}

function modeFromRoute(): CreatorMode | null {
  const modality = routeStringParam("modality")?.toLowerCase()
  if (!modality) return null
  if (modality.includes("image")) return "image"
  if (modality.includes("audio")) return "audio"
  if (modality.includes("digital")) return "digitalHuman"
  if (modality.includes("video")) return "video"
  if (modality.includes("agent")) return "agent"
  return null
}

function assetFieldKind(field: { fieldType: string; fieldKey: string; fieldName: string; placeholder?: string | null }) {
  if (field.fieldType === "image") return "image"
  const text = `${field.fieldKey} ${field.fieldName} ${field.placeholder || ""}`.toLowerCase()
  if (/image|img|picture|photo|frame|cover|avatar|poster|图片|图像|照片|封面|首图/.test(text)) return "image"
  if (/video|clip|movie|视频|短片|影片/.test(text)) return "video"
  if (/audio|voice|sound|speech|music|音频|语音|声音|音乐/.test(text)) return "audio"
  return "file"
}

function assetReplayParams(fields: ToolDetail["fields"], asset: AssetPreviewItem): Record<string, unknown> {
  const params: Record<string, unknown> = {
    sourceAssetUrl: asset.url,
    sourceTaskId: asset.taskId,
    sourceTaskNo: asset.taskNo,
  }
  if (!asset.url) return params
  const mediaFields = fields.filter((field) => field.fieldType === "image" || field.fieldType === "file")
  const target =
    mediaFields.find((field) => assetFieldKind(field) === asset.kind) ||
    mediaFields.find((field) => assetFieldKind(field) === "file") ||
    mediaFields[0]
  if (target) params[target.fieldKey] = asset.url
  return params
}

function consumePendingAssetReplay() {
  const asset = consumeCreatePendingAsset()
  if (!asset) return
  pendingAssetReplay.value = asset
  initialPrompt.value = asset.prompt || asset.rawText || ""
  initialUploadedAssetUrl.value = asset.url || null
  initialUploadedAssetName.value = asset.title || asset.taskNo || asset.toolName || ""
}

function consumeInitialComposerRoute() {
  initialPrompt.value = routeStringParam("prompt") || initialPrompt.value
  initialRatio.value = routeStringParam("ratio") || null
  initialDurationSeconds.value = routeNumberParam("duration")
  initialQuality.value = routeStringParam("quality") || null
  initialOutputCount.value = routeNumberParam("count")
  initialUploadedAssetUrl.value = routeStringParam("asset") || initialUploadedAssetUrl.value
  if (initialUploadedAssetUrl.value && !initialUploadedAssetName.value) {
    initialUploadedAssetName.value = "首页上传素材"
  }
}

async function loadTools() {
  loading.value = true
  error.value = ""
  try {
    const page = await fetchTools({ token: auth.token, query: { pageNo: 1, pageSize: 160 } })
    tools.value = page.list
    const routeMode = modeFromRoute()
    if (routeMode) {
      selectedMode.value = routeMode
    }
    const routeTool = routeStringParam("tool")
    const defaultTool = routeTool
      ? page.list.find((tool) => tool.toolCode === routeTool)
      : selectDefaultTool(page.list, selectedMode.value)
    if (defaultTool) {
      selectedMode.value = creatorModeForTool(defaultTool)
    }
    selectedToolCode.value = defaultTool?.toolCode || ""
  } catch (e) {
    error.value = (e as Error).message || "加载创作工具失败"
  } finally {
    loading.value = false
  }
}

function upsertTask(task: TaskDetail) {
  const index = tasks.value.findIndex((item) => item.taskId === task.taskId)
  if (index >= 0) {
    tasks.value = [
      ...tasks.value.slice(0, index),
      task,
      ...tasks.value.slice(index + 1),
    ]
    return
  }
  tasks.value = [...tasks.value, task]
}

function scrollTimelineToBottom(behavior: ScrollBehavior = "smooth") {
  requestAnimationFrame(() => {
    window.scrollTo({ top: document.documentElement.scrollHeight, behavior })
  })
}

function settleTimelineToBottom(behavior: ScrollBehavior = "auto") {
  scrollTimelineToBottom(behavior)
  for (const delay of [220, 900]) {
    timelineScrollTimers.push(window.setTimeout(() => {
      scrollTimelineToBottom("auto")
      updateComposerCondensedFromScroll()
    }, delay))
  }
}

function updateComposerCondensedFromScroll() {
  const bottomDistance = document.documentElement.scrollHeight - window.scrollY - window.innerHeight
  composerCondensed.value = bottomDistance > 180
}

function expandComposerFromClick(event: MouseEvent) {
  if (!composerCondensed.value) return
  const target = event.target
  if (target instanceof HTMLElement && target.closest("textarea")) {
    composerCondensed.value = false
  }
}

function startTimelinePolling() {
  if (timelinePollTimer.value) return
  timelinePollTimer.value = window.setInterval(() => void refreshTimeline({ showLoading: false }), 2500)
}

function stopTimelinePolling() {
  if (!timelinePollTimer.value) return
  window.clearInterval(timelinePollTimer.value)
  timelinePollTimer.value = null
}

async function refreshTimeline(options: { showLoading?: boolean } = {}) {
  if (!auth.isLoggedIn) return
  const showLoading = options.showLoading ?? true
  if (showLoading) tasksLoading.value = true
  try {
    const response = await fetchTasks({ token: auth.token, query: { pageNo: 1, pageSize: 30 } })
    tasks.value = response.list
    if (showLoading || !composerCondensed.value) {
      scrollTimelineToBottom("auto")
    }
  } catch (e) {
    error.value = (e as Error).message || "加载生成记录失败"
  } finally {
    if (showLoading) tasksLoading.value = false
  }
}

function refreshTimelineFromClick() {
  void refreshTimeline()
}

async function loadSelectedToolDetail() {
  if (!selectedToolCode.value) {
    selectedToolDetail.value = null
    return
  }
  detailLoading.value = true
  error.value = ""
  try {
    selectedToolDetail.value = await fetchToolByCode(selectedToolCode.value, { token: auth.token })
    advancedParams.value = pendingAssetReplay.value ? assetReplayParams(selectedToolDetail.value.fields || [], pendingAssetReplay.value) : {}
  } catch (e) {
    selectedToolDetail.value = null
    error.value = (e as Error).message || "读取工具字段失败"
  } finally {
    detailLoading.value = false
  }
}

function onModeChange(mode: CreatorMode) {
  selectedMode.value = mode
  selectedToolCode.value = selectDefaultTool(tools.value, mode)?.toolCode || ""
}

function resultBlocks(item: CreateTimelineItem) {
  return item.task.result?.contentText ? buildTaskResultBlocks(item.task.result.contentText, item.task) : []
}

function statusIcon(item: CreateTimelineItem) {
  const kind = taskStatusViewKind(item.task.status)
  if (kind === "success") return CheckCircle2
  if (kind === "failed") return XCircle
  if (kind === "running" || kind === "queued") return Loader2
  return Clock3
}

function statusLabel(item: CreateTimelineItem) {
  const kind = taskStatusViewKind(item.task.status)
  if (kind === "success") return "已完成"
  if (kind === "failed") return item.task.errorCode || "生成失败"
  if (kind === "queued") return "排队中"
  if (kind === "running") return taskProgressMessage(item.task.status, item.task.progressMessage)
  return "已取消"
}

function optimisticTaskFromResponse(response: CreateTaskResponse, params: Record<string, unknown>): TaskDetail {
  const tool = selectedSummary.value
  const detail = selectedToolDetail.value
  const now = new Date().toISOString()
  return {
    taskId: response.taskId,
    taskNo: response.taskNo,
    status: response.status,
    progress: response.status === "PROCESSING" ? 20 : 0,
    progressMessage: response.status === "PROCESSING" ? "任务处理中" : "任务已提交，等待调度",
    userId: auth.user?.id ?? 0,
    toolCode: resolvedPreview.value?.toolCode || detail?.toolCode || tool?.toolCode || "",
    toolName: detail?.toolName || tool?.toolName || "AI 工具",
    toolType: detail?.toolType || tool?.toolType || undefined,
    inputModality: detail?.inputModality || tool?.inputModality || undefined,
    outputModality: detail?.outputModality || tool?.outputModality || undefined,
    params,
    result: null,
    createdAt: now,
    queuedAt: now,
    startedAt: response.status === "PROCESSING" ? now : null,
    finishedAt: null,
  }
}

async function handleRegenerate(task: TaskDetail) {
  if (regeneratingTaskIds.value.has(task.taskId)) return
  regeneratingTaskIds.value = new Set([...regeneratingTaskIds.value, task.taskId])
  try {
    await regenerateTask(
      task.taskId,
      {
        params: { ...(task.params || {}) },
        clientRequestId: `${task.taskNo || task.taskId}-retry-${Date.now()}`,
      },
      { token: auth.token },
    )
    await refreshTimeline()
  } catch (e) {
    error.value = (e as Error).message || "重新生成失败"
  } finally {
    const next = new Set(regeneratingTaskIds.value)
    next.delete(task.taskId)
    regeneratingTaskIds.value = next
  }
}

async function handleDelete(task: TaskDetail) {
  if (deletingTaskIds.value.has(task.taskId)) return
  const confirmed = await confirmDelete({
    title: "删除生成记录",
    description: `确定删除「${itemPromptPreview(task)}」这条生成记录吗？删除后生成页和资产库中将不再显示。`,
  })
  if (!confirmed) return

  deletingTaskIds.value = new Set([...deletingTaskIds.value, task.taskId])
  error.value = ""
  try {
    await deleteTask(task.taskId, { token: auth.token })
    tasks.value = tasks.value.filter((item) => item.taskId !== task.taskId)
    notice.value = "生成记录已删除"
  } catch (e) {
    error.value = (e as Error).message || "删除生成记录失败"
  } finally {
    const next = new Set(deletingTaskIds.value)
    next.delete(task.taskId)
    deletingTaskIds.value = next
  }
}

function itemPromptPreview(task: TaskDetail): string {
  const prompt = task.params?.prompt
  if (typeof prompt === "string" && prompt.trim()) return prompt.trim().slice(0, 24)
  return task.toolName || task.taskNo || "这条记录"
}

async function submitFromComposer(state: PolloComposerState) {
  lastComposerState.value = state
  notice.value = ""
  error.value = ""

  if (!auth.isLoggedIn) {
    await router.push({ name: "RootLogin", query: { redirect: "/create" } })
    return
  }

  if (!selectedToolDetail.value) {
    error.value = "请选择一个可用工具"
    return
  }

  const resolved = resolveCreatorTask(state, selectedToolDetail.value, advancedParams.value)
  if (resolved.missingRequiredFields.length > 0) {
    error.value = `请完善高级参数：${resolved.missingRequiredFields.join(", ")}`
    return
  }

  submitting.value = true
  try {
    const created = await createTask(
      {
        toolCode: resolved.toolCode,
        params: resolved.params,
        clientRequestId: randomUUID(),
        sourcePostId: sourcePostIdFromRoute(),
      },
      { token: auth.token },
    )
    upsertTask(optimisticTaskFromResponse(created, resolved.params))
    notice.value = "任务已开始"
    startTimelinePolling()
    settleTimelineToBottom("smooth")
    await refreshTimeline({ showLoading: false })
  } catch (e) {
    if (e instanceof ApiBusinessError && (e.code === "CREDIT_NOT_ENOUGH" || e.code === "AGENT_CREDIT_NOT_ENOUGH")) {
      error.value = "算力不足，请先进入会员与算力页面充值。"
      return
    }
    error.value = (e as Error).message || "创建任务失败"
  } finally {
    submitting.value = false
  }
}

watch(selectedToolCode, loadSelectedToolDetail)
watch(hasActiveTimelineTasks, (active) => {
  if (active) {
    startTimelinePolling()
  } else {
    stopTimelinePolling()
  }
})
watch(timelineItems, () => {
  if (!composerCondensed.value) scrollTimelineToBottom("auto")
})

onMounted(async () => {
  consumePendingAssetReplay()
  consumeInitialComposerRoute()
  await loadTools()
  await refreshTimeline()
  window.addEventListener("scroll", updateComposerCondensedFromScroll, { passive: true })
  window.addEventListener("resize", updateComposerCondensedFromScroll)
  settleTimelineToBottom("auto")
})

onBeforeUnmount(() => {
  stopTimelinePolling()
  window.removeEventListener("scroll", updateComposerCondensedFromScroll)
  window.removeEventListener("resize", updateComposerCondensedFromScroll)
  for (const timer of timelineScrollTimers) window.clearTimeout(timer)
})
</script>

<template>
  <PolloShell>
    <section class="pollo-create-feed-page">
      <div class="pollo-create-feed-head">
        <div>
          <p>生成</p>
          <h1>AI 工具调用记录</h1>
        </div>
        <button type="button" :disabled="tasksLoading" @click="refreshTimelineFromClick">
          <RefreshCw :size="15" :class="{ 'animate-spin': tasksLoading }" />
          刷新
        </button>
      </div>

      <div v-if="notice" class="pollo-alert">{{ notice }}</div>
      <div v-if="error" class="pollo-alert">
        <AlertCircle :size="15" />
        {{ error }}
      </div>

      <div v-if="tasksLoading && timelineItems.length === 0" class="pollo-state">
        <Loader2 class="animate-spin" :size="18" />
        正在加载生成记录
      </div>
      <div v-else-if="timelineItems.length === 0" class="pollo-create-empty">
        <Sparkles :size="22" />
        <strong>还没有生成记录</strong>
        <span>在底部输入想法，选择工具后开始第一条 AI 调用。</span>
      </div>

      <div v-else class="pollo-create-feed">
        <article v-for="item in timelineItems" :key="item.task.taskId" class="pollo-create-card">
          <header class="pollo-create-card-head">
            <div class="pollo-create-brand">
              <span>P</span>
              <strong>{{ item.brandName }}</strong>
            </div>
            <i />
            <span class="pollo-create-chip">{{ item.typeLabel }}</span>
            <span class="pollo-create-chip">{{ item.modelLabel }}</span>
            <time>{{ item.startedAtLabel }}</time>
          </header>

          <div class="pollo-create-prompt">
            <div v-if="item.materials.length" class="pollo-create-materials">
              <figure v-for="material in item.materials" :key="material.key + material.url">
                <img v-if="material.kind === 'image'" :src="material.url" alt="" />
                <video v-else-if="material.kind === 'video'" :src="material.url" muted playsinline />
                <FileUp v-else :size="18" />
              </figure>
            </div>
            <p>{{ item.promptText }}</p>
          </div>

          <div class="pollo-create-result">
            <ResultRenderer v-if="resultBlocks(item).length" :blocks="resultBlocks(item)" mode="compact" />
            <div v-else class="pollo-create-status" :class="taskStatusViewKind(item.task.status)">
              <component :is="statusIcon(item)" :size="18" :class="{ 'animate-spin': taskStatusViewKind(item.task.status) === 'running' }" />
              <span>{{ statusLabel(item) }}</span>
              <div v-if="item.task.progress != null" class="pollo-create-progress">
                <b :style="{ width: item.task.progress + '%' }" />
              </div>
            </div>
          </div>

          <footer class="pollo-create-actions">
            <button type="button" @click="initialPrompt = item.promptText">重新输入提示词</button>
            <button type="button" :disabled="regeneratingTaskIds.has(item.task.taskId)" @click="handleRegenerate(item.task)">
              <Loader2 v-if="regeneratingTaskIds.has(item.task.taskId)" :size="14" class="animate-spin" />
              <RefreshCw v-else :size="14" />
              重新生成
            </button>
            <RouterLink :to="{ name: 'TaskResult', params: { taskId: String(item.task.taskId) } }">查看详情</RouterLink>
            <button
              type="button"
              class="pollo-create-delete"
              :disabled="deletingTaskIds.has(item.task.taskId)"
              aria-label="删除生成记录"
              title="删除生成记录"
              @click="handleDelete(item.task)"
            >
              <Loader2 v-if="deletingTaskIds.has(item.task.taskId)" :size="14" class="animate-spin" />
              <Trash2 v-else :size="14" />
              删除
            </button>
          </footer>
        </article>
        <div ref="bottomSentinelRef" class="pollo-create-bottom-sentinel" aria-hidden="true" />
      </div>

      <div class="pollo-create-composer-spacer" />
      <div class="pollo-create-composer-dock" :class="{ condensed: composerCondensed }" @click.capture="expandComposerFromClick">
        <PolloComposer
          compact
          :show-mode-tabs="false"
          :mode-options="createModeOptions"
          :initial-mode="selectedMode"
          :submitting="submitting"
          :disabled="loading || detailLoading"
          :cost-label="costLabel"
          :tool-id="selectedToolCode"
          :tools="tools"
          :tool-detail="selectedToolDetail"
          :tools-loading="loading || detailLoading"
          :initial-prompt="initialPrompt"
          :initial-ratio="initialRatio"
          :initial-duration-seconds="initialDurationSeconds"
          :initial-quality="initialQuality"
          :initial-output-count="initialOutputCount"
          :initial-uploaded-asset-url="initialUploadedAssetUrl"
          :initial-uploaded-asset-name="initialUploadedAssetName"
          @mode-change="onModeChange"
          @tool-select="selectedToolCode = $event"
          @submit="submitFromComposer"
        />
      </div>
    </section>
  </PolloShell>
</template>
