<script setup lang="ts">
import { computed, ref, watch } from "vue"
import {
  Bot,
  ChevronDown,
  Clapperboard,
  Clock3,
  ImageIcon,
  Mic2,
  Monitor,
  RectangleHorizontal,
  Settings2,
  Sparkles,
  Square,
  Upload,
  Video,
} from "lucide-vue-next"
import { uploadChatFile } from "@/api/aiToolApi"
import type { ToolDetail, ToolSummary } from "@/api/types"
import {
  buildComposerFormatOptions,
  buildComposerModelOptions,
  type ComposerFormatValueOption,
  type CreatorMode,
  type PolloComposerState,
} from "@/adapters/creatorAdapter"

const props = withDefaults(defineProps<{
  title?: string
  compact?: boolean
  initialMode?: CreatorMode
  showModeTabs?: boolean
  disabled?: boolean
  submitting?: boolean
  costLabel?: string
  modeOptions?: Array<{ key: CreatorMode; label: string }>
  toolId?: string | null
  tools?: ToolSummary[]
  toolDetail?: ToolDetail | null
  toolsLoading?: boolean
  initialPrompt?: string
  initialRatio?: string | null
  initialDurationSeconds?: number | null
  initialQuality?: string | null
  initialOutputCount?: number | null
  initialUploadedAssetUrl?: string | null
  initialUploadedAssetName?: string
}>(), {
  title: "思维不停，创作不止",
  compact: false,
  initialMode: "video",
  showModeTabs: true,
  disabled: false,
  submitting: false,
  costLabel: "生成",
  modeOptions: () => [],
  tools: () => [],
  toolDetail: null,
  toolsLoading: false,
  initialPrompt: "",
  initialRatio: null,
  initialDurationSeconds: null,
  initialQuality: null,
  initialOutputCount: null,
  initialUploadedAssetUrl: null,
  initialUploadedAssetName: "",
})

const emit = defineEmits<{
  modeChange: [mode: CreatorMode]
  toolSelect: [toolCode: string]
  submit: [state: PolloComposerState]
}>()

const defaultModes = [
  { key: "video", label: "视频", icon: Clapperboard },
  { key: "image", label: "图片", icon: ImageIcon },
  { key: "agent", label: "智能体", icon: Bot },
] as const
const modeIconMap = {
  video: Clapperboard,
  image: ImageIcon,
  agent: Bot,
  digitalHuman: Bot,
  audio: Mic2,
} as const
const modes = computed(() => {
  const options = props.modeOptions.length ? props.modeOptions : defaultModes
  return options.map((item) => ({ ...item, icon: modeIconMap[item.key] || Bot }))
})

const mode = ref<CreatorMode>(props.initialMode)
const prompt = ref(props.initialPrompt)
const generationType = ref("文本/图像生成视频")
const selectedModelKey = ref("auto")
const ratio = ref(props.initialRatio || "16:9")
const imageRatio = ref(props.initialRatio || "1:1")
const imageCount = ref(props.initialOutputCount || 1)
const duration = ref(props.initialDurationSeconds || 5)
const quality = ref(props.initialQuality || "720p")
const openMenu = ref<string | null>(null)
const fileInputRef = ref<HTMLInputElement | null>(null)
const uploadedAssetUrl = ref<string | null>(props.initialUploadedAssetUrl)
const uploadedAssetName = ref(props.initialUploadedAssetName)
const uploadError = ref("")
const uploading = ref(false)

const generationOptions = computed(() => {
  if (mode.value === "image") return ["文本/图像生成图片", "文生图像", "图生图像", "图片编辑"]
  if (mode.value === "digitalHuman") return ["数字人口播", "数字人视频", "形象讲解", "商品口播"]
  if (mode.value === "audio") return ["文本转语音", "AI 配音", "音频生成", "声音克隆"]
  if (mode.value === "agent") return ["自动", "复刻视频广告", "故事视频", "UGC 视频广告"]
  return ["文本/图像生成视频", "文生视频", "图生视频", "参考生成视频", "视频转视频"]
})

const modelOptions = computed(() => buildComposerModelOptions(props.tools, mode.value))
const configuredModelOptions = computed(() => modelOptions.value.filter((option) => !option.auto && option.toolCode))
const selectedModelOption = computed(() => {
  return (
    modelOptions.value.find((option) => option.key === selectedModelKey.value) ||
    modelOptions.value.find((option) => option.toolCode && option.toolCode === props.toolId) ||
    modelOptions.value[0]
  )
})
const selectedModelLabel = computed(() => {
  if (props.toolsLoading) return "加载中"
  if (configuredModelOptions.value.length === 0) {
    if (mode.value === "image") return "暂无图片模型"
    if (mode.value === "digitalHuman") return "暂无数字人工具"
    if (mode.value === "audio") return "暂无音频工具"
    return "暂无视频模型"
  }
  return selectedModelOption.value?.label || "自动选择"
})
const selectedToolCode = computed(() => selectedModelOption.value?.toolCode || undefined)
const configuredFormatOptions = computed(() => buildComposerFormatOptions(props.toolDetail?.fields || []))
const durationOptions = computed(() => configuredFormatOptions.value.duration)
const qualityOptions = computed(() => configuredFormatOptions.value.quality)
const ratioOptions = computed(() => configuredFormatOptions.value.ratio)
const imageRatioOptions = computed(() => configuredFormatOptions.value.ratio)
const imageCountOptions = computed(() => configuredFormatOptions.value.count)
const formatLabels = computed(() => configuredFormatOptions.value.labels)
const canGenerate = computed(() =>
  prompt.value.trim().length > 0 &&
  Boolean(selectedToolCode.value) &&
  !props.disabled &&
  !props.submitting &&
  !uploading.value,
)
const durationLabel = computed(() => optionDisplayLabel(durationOptions.value, duration.value, `${duration.value}s`))
const qualityLabel = computed(() => optionDisplayLabel(qualityOptions.value, quality.value, quality.value))
const videoRatioLabel = computed(() => optionDisplayLabel(ratioOptions.value, ratio.value, ratio.value))
const imageRatioLabel = computed(() => optionDisplayLabel(imageRatioOptions.value, imageRatio.value, imageRatio.value))
const imageCountLabel = computed(() => optionDisplayLabel(imageCountOptions.value, imageCount.value, String(imageCount.value)))
const promptPlaceholder = computed(() => {
  if (mode.value === "audio") return "输入配音文案、音色要求或音频处理想法"
  if (mode.value === "digitalHuman") return "输入数字人口播脚本、场景和形象要求"
  if (mode.value === "agent") return "分享你的创意想法，或上传素材/链接，剩下的交给 AI 来完成。"
  return "输入灵感，即刻创作！"
})
const agentIdeas = ["复刻视频广告", "故事视频", "动漫视频", "爆款短视频", "UGC 视频广告", "解说视频", "音乐视频", "新闻视频"]

function optionDisplayLabel<T extends string | number>(
  options: ComposerFormatValueOption<T>[],
  value: T,
  fallback: string,
): string {
  return options.find((option) => option.value === value)?.label || fallback
}

function firstValue<T extends string | number>(options: ComposerFormatValueOption<T>[]): T | undefined {
  return options[0]?.value
}

function syncFormatDefaults() {
  const defaults = configuredFormatOptions.value.defaults
  if (mode.value === "image") {
    const nextRatio = props.initialRatio || defaults.ratio || firstValue(imageRatioOptions.value)
    if (nextRatio && !imageRatioOptions.value.some((option) => option.value === imageRatio.value)) {
      imageRatio.value = nextRatio
    }
    const nextCount = props.initialOutputCount || defaults.count || firstValue(imageCountOptions.value)
    if (nextCount && !imageCountOptions.value.some((option) => option.value === imageCount.value)) {
      imageCount.value = nextCount
    }
    return
  }

  const nextDuration = props.initialDurationSeconds || defaults.duration || firstValue(durationOptions.value)
  if (nextDuration && !durationOptions.value.some((option) => option.value === duration.value)) {
    duration.value = nextDuration
  }
  const nextQuality = props.initialQuality || defaults.quality || firstValue(qualityOptions.value)
  if (nextQuality && !qualityOptions.value.some((option) => option.value === quality.value)) {
    quality.value = nextQuality
  }
  const nextRatio = props.initialRatio || defaults.ratio || firstValue(ratioOptions.value)
  if (nextRatio && !ratioOptions.value.some((option) => option.value === ratio.value)) {
    ratio.value = nextRatio
  }
}

function openFormatMenu() {
  if (mode.value === "image") return
  openMenu.value = openMenu.value === "format" ? null : "format"
}

function openImageFormatMenu() {
  if (mode.value !== "image") return
  openMenu.value = openMenu.value === "imageFormat" ? null : "imageFormat"
}

function applyMode(nextMode: CreatorMode, emitChange: boolean) {
  mode.value = nextMode
  generationType.value = generationOptions.value[0]
  selectedModelKey.value = "auto"
  openMenu.value = null
  if (emitChange) emit("modeChange", nextMode)
}

function selectMode(nextMode: CreatorMode) {
  applyMode(nextMode, true)
}

function currentState(): PolloComposerState {
  return {
    mode: mode.value,
    prompt: prompt.value,
    generationType: generationType.value,
    modelLabel: selectedModelLabel.value,
    toolCode: selectedToolCode.value,
    ratio: mode.value === "image" ? imageRatio.value : ratio.value,
    durationSeconds: mode.value === "image" ? undefined : duration.value,
    quality: mode.value === "image" ? undefined : quality.value,
    outputCount: mode.value === "image" ? imageCount.value : undefined,
    uploadedAssetUrl: uploadedAssetUrl.value,
  }
}

function selectModel(key: string) {
  selectedModelKey.value = key
  openMenu.value = null
  const option = modelOptions.value.find((item) => item.key === key)
  if (option?.toolCode) emit("toolSelect", option.toolCode)
}

function uploadAccept(): string {
  if (mode.value === "image") return "image/*"
  if (mode.value === "audio") return "audio/*,.mp3,.wav,.m4a,.aac"
  if (mode.value === "agent") return "image/*,video/*,audio/*,.pdf,.txt,.doc,.docx"
  return "image/*,video/*"
}

function openUploadPicker() {
  if (props.disabled || props.submitting || uploading.value) return
  fileInputRef.value?.click()
}

async function onFilePicked(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  uploadError.value = ""
  uploading.value = true
  try {
    const uploaded = await uploadChatFile(file, { toolId: props.toolId || null })
    if (uploaded?.url) {
      uploadedAssetUrl.value = uploaded.url
      uploadedAssetName.value = file.name
    } else {
      uploadError.value = "上传完成但未返回资源地址"
    }
  } catch (error) {
    uploadError.value = error instanceof Error ? error.message : "上传失败"
  } finally {
    uploading.value = false
    input.value = ""
  }
}

function submit() {
  if (!canGenerate.value) return
  emit("submit", currentState())
}

watch(() => props.initialMode, (nextMode) => applyMode(nextMode, false), { immediate: true })
watch(() => props.initialPrompt, (nextPrompt) => {
  prompt.value = nextPrompt
})
watch(() => props.toolId, (nextToolId) => {
  if (!nextToolId) {
    selectedModelKey.value = "auto"
    return
  }
  const matched = modelOptions.value.find((option) => option.toolCode === nextToolId)
  selectedModelKey.value = matched?.key || "auto"
}, { immediate: true })
watch(modelOptions, (options) => {
  if (options.some((option) => option.key === selectedModelKey.value)) return
  selectedModelKey.value = "auto"
}, { immediate: true })
watch(configuredFormatOptions, syncFormatDefaults, { immediate: true, deep: true })
watch(() => props.initialRatio, (nextRatio) => {
  if (!nextRatio) return
  ratio.value = nextRatio
  imageRatio.value = nextRatio
})
watch(() => props.initialDurationSeconds, (nextDuration) => {
  if (nextDuration) duration.value = nextDuration
})
watch(() => props.initialQuality, (nextQuality) => {
  if (nextQuality) quality.value = nextQuality
})
watch(() => props.initialOutputCount, (nextCount) => {
  if (nextCount) imageCount.value = nextCount
})
watch(() => props.initialUploadedAssetUrl, (nextUrl) => {
  uploadedAssetUrl.value = nextUrl
})
watch(() => props.initialUploadedAssetName, (nextName) => {
  uploadedAssetName.value = nextName
})
</script>

<template>
  <section class="pollo-composer-wrap" :class="{ compact }">
    <h1 v-if="!compact" class="pollo-home-title">
      <Sparkles :size="20" fill="currentColor" />
      {{ title }}
      <Sparkles :size="20" fill="currentColor" />
    </h1>

    <div v-if="!compact && showModeTabs" class="pollo-mode-row">
      <div class="pollo-mode-tabs">
        <button v-for="item in modes" :key="item.key" :class="{ active: mode === item.key }" @click="selectMode(item.key)">
          <component :is="item.icon" :size="28" />
          {{ item.label }}
        </button>
      </div>
    </div>

    <div class="pollo-composer">
      <div class="pollo-composer-input" :class="{ tall: compact }">
        <button
          class="pollo-upload"
          type="button"
          :disabled="disabled || submitting || uploading"
          :title="uploadedAssetName || uploadError || '上传参考素材'"
          @click="openUploadPicker"
        >
          <Upload :size="20" />
        </button>
        <input
          ref="fileInputRef"
          class="sr-only"
          type="file"
          :accept="uploadAccept()"
          @change="onFilePicked"
        />
        <textarea v-model="prompt" name="prompt" aria-label="创作提示词" :placeholder="promptPlaceholder" />
      </div>
      <div v-if="uploadedAssetName || uploading || uploadError" class="pollo-upload-status" :class="{ error: uploadError }">
        <span v-if="uploading">素材上传中...</span>
        <span v-else-if="uploadError">{{ uploadError }}</span>
        <span v-else>已添加素材：{{ uploadedAssetName }}</span>
      </div>
      <div class="pollo-composer-controls">
        <template v-if="mode === 'agent'">
          <div class="pollo-select-chip">
            <button class="pollo-chip" type="button" @click="openMenu = openMenu === 'type' ? null : 'type'">
              {{ generationType }}<ChevronDown :size="14" />
            </button>
            <div v-if="openMenu === 'type'" class="pollo-menu-pop">
              <button v-for="item in generationOptions" :key="item" @click="generationType = item; openMenu = null">{{ item }}</button>
            </div>
          </div>
          <button class="pollo-chip" type="button">风格</button>
          <button class="pollo-icon-chip" type="button" aria-label="高级设置"><Settings2 :size="16" /></button>
          <em>50 额度</em>
          <button class="pollo-generate" :disabled="!canGenerate" @click="submit">
            <Sparkles :size="16" />{{ submitting ? "提交中" : costLabel }}
          </button>
        </template>
        <template v-else>
          <div class="pollo-select-chip">
            <button class="pollo-chip active" type="button" @click="openMenu = openMenu === 'mode' ? null : 'mode'">
              <Video v-if="mode === 'video'" :size="16" />
              <ImageIcon v-else-if="mode === 'image'" :size="16" />
              <Bot v-else-if="mode === 'digitalHuman'" :size="16" />
              <Mic2 v-else-if="mode === 'audio'" :size="16" />
              <Bot v-else :size="16" />
              {{ modes.find((item) => item.key === mode)?.label || "工具" }}<ChevronDown :size="14" />
            </button>
            <div v-if="openMenu === 'mode'" class="pollo-menu-pop">
              <button v-for="item in modes" :key="item.key" @click="selectMode(item.key); openMenu = null">{{ item.label }}</button>
            </div>
          </div>
          <div class="pollo-select-chip">
            <button class="pollo-chip" type="button" @click="openMenu = openMenu === 'type' ? null : 'type'">{{ generationType }}<ChevronDown :size="14" /></button>
            <div v-if="openMenu === 'type'" class="pollo-menu-pop">
              <button v-for="item in generationOptions" :key="item" @click="generationType = item; openMenu = null">{{ item }}</button>
            </div>
          </div>
          <div class="pollo-select-chip">
            <button class="pollo-chip" type="button" @click="openMenu = openMenu === 'model' ? null : 'model'">{{ selectedModelLabel }}</button>
            <div v-if="openMenu === 'model'" class="pollo-menu-pop">
              <button
                v-for="item in modelOptions"
                :key="item.key"
                :disabled="!item.auto && !item.toolCode"
                @click="selectModel(item.key)"
              >
                {{ item.label }}
              </button>
            </div>
          </div>
          <div v-if="mode !== 'image' && mode !== 'audio' && (durationOptions.length || qualityOptions.length || ratioOptions.length)" class="pollo-select-chip pollo-format-chip-group">
            <button v-if="durationOptions.length" class="pollo-chip pollo-format-value" type="button" @click="openFormatMenu"><Clock3 :size="15" />{{ durationLabel }}</button>
            <button v-if="qualityOptions.length" class="pollo-chip pollo-format-value" type="button" @click="openFormatMenu">{{ qualityLabel }}</button>
            <button v-if="ratioOptions.length" class="pollo-chip pollo-format-value" type="button" @click="openFormatMenu"><RectangleHorizontal :size="15" />{{ videoRatioLabel }}</button>
            <div v-if="openMenu === 'format'" class="pollo-format-pop">
              <div v-if="durationOptions.length" class="pollo-format-section">
                <p>{{ formatLabels.duration }}</p>
                <div class="pollo-format-options two">
                  <button v-for="item in durationOptions" :key="item.value" :class="{ active: duration === item.value }" type="button" @click="duration = item.value">{{ item.label }}</button>
                </div>
              </div>
              <div v-if="qualityOptions.length" class="pollo-format-section">
                <p>{{ formatLabels.quality }}</p>
                <div class="pollo-format-options">
                  <button v-for="item in qualityOptions" :key="item.value" :class="{ active: quality === item.value }" type="button" @click="quality = item.value">{{ item.label }}</button>
                </div>
              </div>
              <div v-if="ratioOptions.length" class="pollo-format-section">
                <p>{{ formatLabels.ratio }}</p>
                <div class="pollo-format-options pollo-ratio-options">
                  <button v-for="item in ratioOptions" :key="item.value" :class="{ active: ratio === item.value }" type="button" @click="ratio = item.value">
                    <Square v-if="item.value === '1:1'" :size="17" />
                    <RectangleHorizontal v-else-if="item.value === '16:9' || item.value === '4:3'" :size="18" />
                    <Monitor v-else :size="17" />
                    {{ item.label }}
                  </button>
                </div>
              </div>
            </div>
          </div>
          <div v-if="mode === 'image' && (imageRatioOptions.length || imageCountOptions.length)" class="pollo-select-chip pollo-image-format-chip-group">
            <button v-if="imageRatioOptions.length" class="pollo-chip pollo-image-format-value" type="button" @click="openImageFormatMenu">
              <Square :size="15" />{{ imageRatioLabel }}
            </button>
            <button v-if="imageCountOptions.length" class="pollo-chip pollo-image-format-value" type="button" @click="openImageFormatMenu">
              <ImageIcon :size="15" />{{ imageCountLabel }}
            </button>
            <div v-if="openMenu === 'imageFormat'" class="pollo-format-pop pollo-image-format-pop">
              <div v-if="imageRatioOptions.length" class="pollo-format-section">
                <p>{{ formatLabels.ratio }}</p>
                <div class="pollo-format-options pollo-image-ratio-options">
                  <button v-for="item in imageRatioOptions" :key="item.value" :class="{ active: imageRatio === item.value }" type="button" @click="imageRatio = item.value">
                    <Square v-if="item.value === '1:1'" :size="17" />
                    <RectangleHorizontal v-else-if="item.value === '16:9' || item.value === '3:2' || item.value === '4:3'" :size="18" />
                    <Monitor v-else :size="17" />
                    {{ item.label }}
                  </button>
                </div>
              </div>
              <div v-if="imageCountOptions.length" class="pollo-format-section">
                <p>{{ formatLabels.count }}</p>
                <div class="pollo-format-options pollo-image-count-options">
                  <button v-for="item in imageCountOptions" :key="item.value" :class="{ active: imageCount === item.value }" type="button" @click="imageCount = item.value">{{ item.label }}</button>
                </div>
              </div>
            </div>
          </div>
          <button v-if="mode === 'image'" class="pollo-chip pollo-style-chip" type="button"><span />自动</button>
          <button class="pollo-icon-chip" type="button" aria-label="高级设置"><Settings2 :size="16" /></button>
          <em>50 额度</em>
          <button class="pollo-generate" :disabled="!canGenerate" @click="submit">
            <Sparkles :size="16" />{{ submitting ? "提交中" : costLabel }}
          </button>
        </template>
      </div>
    </div>

    <div v-if="!compact && mode === 'agent'" class="pollo-home-agent-pills">
      <button v-for="idea in agentIdeas" :key="idea" type="button" @click="prompt = idea">{{ idea }}</button>
    </div>
  </section>
</template>
