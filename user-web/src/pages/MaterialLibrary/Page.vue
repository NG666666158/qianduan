<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue"
import { RouterLink } from "vue-router"
import {
  Download,
  Filter,
  FolderPlus,
  LoaderCircle,
  Trash2,
} from "lucide-vue-next"
import AppShell from "@/components/AppShell.vue"
import AssetCard from "@/components/AssetCard.vue"
import AssetPreviewModal from "@/components/AssetPreviewModal.vue"
import { confirmDelete } from "@/composables/useConfirmDelete"
import { deleteTask, fetchTasks } from "@/api/taskApi"
import { publishCommunityPost, unpublishCommunityPost } from "@/api/communityApi"
import { fetchTools } from "@/api/toolApi"
import type { TaskDetail, ToolSummary } from "@/api/types"
import type { AssetPreviewItem, AssetPreviewRecommendation } from "@/types/assetPreview"
import type { ResultBlock } from "@/types/result"
import { userRoutes } from "@/router/userRoutes"
import { useAuthStore } from "@/store/authStore"
import { assetFromTask, taskPromptPreview } from "@/utils/assetPreviewAdapter"
import { openCreateWithAsset } from "@/utils/assetReplay"
import { buildTaskResultBlocks } from "@/utils/taskResultBlocks"

type MaterialModality = "all" | "IMAGE" | "VIDEO" | "AUDIO" | "TEXT" | "OTHER"

type MaterialItem = {
  task: TaskDetail
  blocks: ResultBlock[]
  modality: Exclude<MaterialModality, "all">
}

type MaterialAssetItem = MaterialItem & {
  asset: AssetPreviewItem
}

const auth = useAuthStore()
const PAGE_SIZE = 80
const loading = ref(false)
const loadingMore = ref(false)
const error = ref("")
const tasks = ref<TaskDetail[]>([])
const tools = ref<ToolSummary[]>([])
const currentPage = ref(1)
const hasNextPage = ref(false)
const selectedModality = ref<MaterialModality>("all")
const selectTool = ref("all")
const sortType = ref("desc")
const selectedCount = ref(0)
const deletingTaskId = ref<number | null>(null)
const previewAsset = ref<AssetPreviewItem | null>(null)

const modalityOptions: Array<{ value: MaterialModality; label: string }> = [
  { value: "all", label: "全部作品" },
  { value: "IMAGE", label: "图片" },
  { value: "VIDEO", label: "视频" },
  { value: "AUDIO", label: "音频" },
  { value: "TEXT", label: "文本" },
  { value: "OTHER", label: "其他" },
]

const originMaterials = computed<MaterialItem[]>(() =>
  tasks.value
    .filter((task) => task.status === "SUCCESS" && task.result?.contentText)
    .map((task) => {
      const blocks = buildTaskResultBlocks(task.result?.contentText || "", task)
      return {
        task,
        blocks,
        modality: inferModality(task, blocks),
      }
    }),
)

const materials = computed(() => {
  let list = [...originMaterials.value]
  if (selectedModality.value !== "all") {
    list = list.filter((item) => item.modality === selectedModality.value)
  }
  if (selectTool.value !== "all") {
    list = list.filter((item) => item.task.toolName === selectTool.value)
  }
  list.sort((a, b) => {
    const timeA = new Date(a.task.createdAt || 0).getTime()
    const timeB = new Date(b.task.createdAt || 0).getTime()
    return sortType.value === "desc" ? timeB - timeA : timeA - timeB
  })
  return list
})

const materialAssets = computed<MaterialAssetItem[]>(() =>
  materials.value
    .map((item) => {
      const asset = assetFromMaterial(item)
      return asset ? { ...item, asset } : null
    })
    .filter((item): item is MaterialAssetItem => Boolean(item)),
)

const toolOptions = computed(() => {
  const source =
    selectedModality.value === "all"
      ? originMaterials.value
      : originMaterials.value.filter((item) => item.modality === selectedModality.value)
  return Array.from(new Set(source.map((item) => item.task.toolName).filter(Boolean)))
})
const previewRecommendations = computed<AssetPreviewRecommendation[]>(() =>
  previewAsset.value ? recommendToolsForAsset(previewAsset.value) : [],
)

watch(selectedModality, () => {
  selectTool.value = "all"
})

async function loadMaterials() {
  await loadMaterialPage(1, true)
  await loadTools()
}

async function loadMaterialPage(pageNo: number, reset = false) {
  if (reset) {
    loading.value = true
  } else {
    loadingMore.value = true
  }
  error.value = ""
  try {
    const response = await fetchTasks({
      token: auth.token,
      query: { status: "SUCCESS", pageNo, pageSize: PAGE_SIZE },
    })
    tasks.value = reset ? response.list : [...tasks.value, ...response.list]
    currentPage.value = pageNo
    hasNextPage.value = response.hasNext
  } catch (err) {
    error.value = err instanceof Error ? err.message : "加载素材库失败"
    if (reset) {
      tasks.value = []
      hasNextPage.value = false
    }
  } finally {
    loading.value = false
    loadingMore.value = false
  }
}

async function loadTools() {
  try {
    const toolResponse = await fetchTools({ token: auth.token, query: { pageNo: 1, pageSize: 120 } })
    tools.value = toolResponse.list
  } catch (err) {
    error.value = err instanceof Error ? err.message : "加载工具推荐失败"
  }
}

async function loadMoreMaterials() {
  if (loading.value || loadingMore.value || !hasNextPage.value) return
  await loadMaterialPage(currentPage.value + 1)
}

function inferModality(task: TaskDetail, blocks: ResultBlock[]): Exclude<MaterialModality, "all"> {
  const raw = (task.outputModality || task.result?.resourceType || "").toUpperCase()
  if (raw === "IMAGE" || blocks.some((block) => block.type === "image")) return "IMAGE"
  if (raw === "VIDEO" || blocks.some((block) => block.type === "video")) return "VIDEO"
  if (raw === "AUDIO" || blocks.some((block) => block.type === "audio")) return "AUDIO"
  if (raw === "TEXT" || blocks.some((block) => block.type === "text" || block.type === "report")) return "TEXT"
  return "OTHER"
}

function assetFromMaterial(item: MaterialItem): AssetPreviewItem | null {
  return assetFromTask(item.task, {
    blocks: item.blocks,
    idPrefix: "material",
    source: "private",
    modality: item.modality,
  })
}

function openAssetPreview(item: MaterialAssetItem) {
  previewAsset.value = item.asset
}

function updateTaskCommunityState(taskId: number, communityPostId?: number, promptVisible?: boolean) {
  tasks.value = tasks.value.map((task) =>
    task.taskId === taskId
      ? {
          ...task,
          communityPostId: communityPostId ?? null,
          communityPromptVisible: communityPostId != null ? Boolean(promptVisible) : null,
        }
      : task,
  )
}

function normalizeModality(value?: string | null) {
  return (value || "TEXT").trim().toUpperCase()
}

function recommendToolsForAsset(asset: AssetPreviewItem): AssetPreviewRecommendation[] {
  const target = asset.kind === "image" ? "IMAGE" : asset.kind === "video" ? "VIDEO" : asset.kind === "audio" ? "AUDIO" : ""
  const keyword = asset.kind === "image" ? /图|图片|影像|photo|image|img|改图|参考/i : asset.kind === "video" ? /视频|短片|video|clip|movie/i : /音频|音乐|audio|voice|tts/i
  const matches = tools.value.filter((tool) => {
    const input = normalizeModality(tool.inputModality)
    const text = `${tool.toolName} ${tool.description || ""} ${tool.configNote || ""} ${tool.toolCode}`
    return (
      (target && (input.includes(target) || input.includes("MULTIMODAL") || input.includes("FILE"))) ||
      keyword.test(text)
    )
  })
  return (matches.length ? matches : tools.value).slice(0, 8)
}

function useAssetWithTool(tool: AssetPreviewRecommendation) {
  if (previewAsset.value) openCreateWithAsset(previewAsset.value, tool)
  previewAsset.value = null
}

function openPreviewTask(asset: AssetPreviewItem) {
  if (!asset.taskId) return
  window.location.href = `/tasks/${asset.taskId}/result`
}

async function publishPreviewAsset(asset: AssetPreviewItem) {
  if (!auth.token || !asset.taskId) return
  try {
    const post = await publishCommunityPost(
      {
        taskId: asset.taskId,
        title: asset.title,
        description: asset.subtitle || null,
        promptVisible: asset.promptVisible ?? false,
      },
      { token: auth.token },
    )
    updateTaskCommunityState(asset.taskId, post.id, post.promptVisible)
    previewAsset.value = { ...asset, communityPostId: post.id, promptVisible: post.promptVisible }
  } catch (err) {
    const message = err instanceof Error ? err.message : "发布失败"
    window.alert(message)
  }
}

async function unpublishPreviewAsset(asset: AssetPreviewItem) {
  if (!auth.token || !asset.communityPostId) return
  try {
    await unpublishCommunityPost(asset.communityPostId, { token: auth.token })
    if (asset.taskId) updateTaskCommunityState(asset.taskId)
    previewAsset.value = { ...asset, communityPostId: undefined }
  } catch (err) {
    const message = err instanceof Error ? err.message : "撤回失败"
    window.alert(message)
  }
}

async function removeMaterial(item: MaterialItem) {
  if (deletingTaskId.value) return
  const name = taskPromptPreview(item.task) || item.task.toolName || item.task.taskNo
  const confirmed = await confirmDelete({
    title: "删除素材",
    description: `确定删除「${name}」这个素材吗？删除后素材库和任务历史中将不再显示。`,
  })
  if (!confirmed) return
  deletingTaskId.value = item.task.taskId
  error.value = ""
  try {
    await deleteTask(item.task.taskId, { token: auth.token })
    tasks.value = tasks.value.filter((task) => task.taskId !== item.task.taskId)
  } catch (err) {
    error.value = err instanceof Error ? err.message : "删除素材失败"
  } finally {
    deletingTaskId.value = null
  }
}

onMounted(loadMaterials)
</script>

<template>
  <AppShell>
    <div class="mx-auto h-full w-full max-w-[1540px] px-5 py-7">
      <section class="pollo-assets-head">
        <h1>资产</h1>
        <div class="pollo-asset-mode-tabs">
          <button class="active" type="button">资产</button>
          <RouterLink to="/agent">智能体</RouterLink>
          <RouterLink to="/image">图片</RouterLink>
        </div>
      </section>

      <div class="pollo-asset-filter-row">
        <button
          v-for="option in modalityOptions"
          :key="option.value"
          type="button"
          class="pollo-filter-pill"
          :class="{ active: selectedModality === option.value }"
          @click="selectedModality = option.value"
        >
          {{ option.label.replace('作品', '') }}
        </button>
      </div>

      <div class="pollo-asset-toolbar">
        <span><Filter class="h-4 w-4" />收藏夹</span>
        <em>已选择 {{ selectedCount }} item 个</em>
        <button type="button" :disabled="selectedCount === 0"><Trash2 :size="15" />删除</button>
        <button type="button" :disabled="selectedCount === 0"><FolderPlus :size="15" />添加到收藏夹</button>
        <button type="button" :disabled="selectedCount === 0"><Download :size="15" />下载</button>
        <button type="button" @click="selectedCount = selectedCount ? 0 : 1">选择</button>
        <div class="pollo-asset-toolbar-selects">
          <select v-model="selectTool">
            <option value="all">全部工具</option>
            <option v-for="tool in toolOptions" :key="tool" :value="tool">
              {{ tool }}
            </option>
          </select>
          <select v-model="sortType">
            <option value="desc">最新时间</option>
            <option value="asc">最早时间</option>
          </select>
        </div>
      </div>

      <div
        v-if="error"
        class="mb-6 flex items-center gap-2 rounded-xl border border-red-100 bg-red-50 p-4 text-sm text-red-600 shadow-sm"
      >
        <div class="h-1.5 w-1.5 rounded-full bg-red-500"></div>
        {{ error }}
      </div>

      <div v-if="loading" class="flex flex-col items-center justify-center py-20 text-muted-foreground">
        <LoaderCircle class="mb-3 h-8 w-8 animate-spin" />
        <p class="text-sm">正在加载素材库...</p>
      </div>

      <div
        v-else-if="materialAssets.length === 0"
        class="pollo-asset-empty"
      >
        <img src="/pollo-assets/feature-video-tools.png" alt="" />
        <h3>哎呀！看来你还没有生成任何内容。</h3>
        <p>切换筛选条件，或完成一次 AI 任务生成新的作品。</p>
        <RouterLink
          :to="userRoutes.toolList"
          class="pollo-pink-button"
        >
          去创建任务
        </RouterLink>
      </div>

      <div v-else class="columns-1 gap-5 sm:columns-2 lg:columns-3 2xl:columns-4">
        <AssetCard
          v-for="item in materialAssets"
          :key="item.task.taskId"
          :asset="item.asset"
          source="private"
          class="mb-5"
          @open="openAssetPreview(item)"
        >
          <template #media-actions>
            <button
              type="button"
              class="absolute right-3 top-3 inline-flex h-8 w-8 items-center justify-center rounded-full bg-black/55 text-white/55 opacity-0 shadow-sm backdrop-blur transition hover:bg-red-500/15 hover:text-red-300 group-hover:opacity-100 disabled:cursor-not-allowed disabled:opacity-70"
              :disabled="deletingTaskId === item.task.taskId"
              :title="`删除素材：${taskPromptPreview(item.task)}`"
              @click.stop="removeMaterial(item)"
            >
              <LoaderCircle v-if="deletingTaskId === item.task.taskId" class="h-4 w-4 animate-spin" />
              <Trash2 v-else class="h-4 w-4" />
            </button>
          </template>
          <template #footer>
            <span class="truncate text-xs text-white/35">{{ item.task.toolCode }}</span>
            <RouterLink
              :to="userRoutes.taskResult(String(item.task.taskId))"
              class="inline-flex shrink-0 items-center gap-1 text-xs font-medium text-primary transition hover:text-white"
              @click.stop
            >
              查看完整内容
            </RouterLink>
          </template>
        </AssetCard>
      </div>

      <div v-if="!loading && (hasNextPage || loadingMore)" class="mt-8 flex justify-center">
        <button
          type="button"
          class="pollo-pink-button inline-flex items-center justify-center gap-2 disabled:cursor-not-allowed disabled:opacity-60"
          :disabled="loadingMore"
          @click="loadMoreMaterials"
        >
          <LoaderCircle v-if="loadingMore" class="h-4 w-4 animate-spin" />
          {{ loadingMore ? "正在加载更多素材..." : "加载更多素材" }}
        </button>
      </div>
    </div>
    <AssetPreviewModal
      :asset="previewAsset"
      :recommendations="previewRecommendations"
      @close="previewAsset = null"
      @use-tool="useAssetWithTool"
      @open-task="openPreviewTask"
      @publish="publishPreviewAsset"
      @unpublish="unpublishPreviewAsset"
    />
  </AppShell>
</template>
