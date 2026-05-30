<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { Bot, ChevronDown, Clapperboard, Clock3, ImageIcon, Monitor, RectangleHorizontal, Settings2, Sparkles, Square, Upload, Video } from "lucide-vue-next"
import { studioApi, type GeneratePayload } from "@/services/studioApi"

type ComposerMode = "video" | "image" | "agent"

const props = withDefaults(defineProps<{
  title?: string
  compact?: boolean
  initialMode?: ComposerMode
  showModeTabs?: boolean
}>(), {
  title: "思维不停，创作不止",
  compact: false,
  initialMode: "video",
  showModeTabs: true,
})

const emit = defineEmits<{
  (event: "mode-change", mode: ComposerMode): void
}>()

const modes = [
  { key: "video", label: "视频", icon: Clapperboard },
  { key: "image", label: "图片", icon: ImageIcon },
  { key: "agent", label: "智能体", icon: Bot },
] as const

const mode = ref<ComposerMode>(props.initialMode)
const prompt = ref("")
const generationType = ref("文本/图像生视频")
const model = ref("Pollo 2.0")
const ratio = ref("16:9")
const imageRatio = ref("1:1")
const imageCount = ref(1)
const duration = ref(5)
const quality = ref("720p")
const openMenu = ref<string | null>(null)
const isSubmitting = ref(false)

const generationOptions = computed(() => {
  if (mode.value === "image") return ["文本/图像生图像", "文生图像", "图生图像", "图片编辑"]
  if (mode.value === "agent") return ["自动", "复刻视频广告", "故事视频", "UGC视频广告"]
  return ["文本/图像生视频", "文生视频", "图生视频", "参考生视频", "视频转视频"]
})

const modelOptions = computed(() => {
  if (mode.value === "image") return ["Pollo Image 1.6", "GPT Image 2", "Nano Banana 2"]
  if (mode.value === "agent") return ["自动", "Marketing Agent", "Viral Agent"]
  return ["Pollo 2.0", "Pollo 2.5", "Kling 3.0", "Seedance 2.0"]
})

const formatOptions = {
  duration: [5, 10],
  quality: ["480p", "720p", "1080p"],
  ratio: ["16:9", "9:16", "4:3", "3:4", "1:1"],
}
const imageFormatOptions = {
  ratio: ["1:1", "16:9", "3:2", "2:3", "3:4", "4:3", "9:16"],
  count: [1, 2, 3, 4],
}
const cost = computed(() => mode.value === "image" ? 4 : mode.value === "agent" ? 80 : 10)
const canGenerate = computed(() => prompt.value.trim().length > 0 && !isSubmitting.value)
const ratioLabel = computed(() => mode.value === "image" ? imageRatio.value : ratio.value)
const promptPlaceholder = computed(() => {
  if (mode.value === "agent") return "分享你的创意想法，或上传素材/链接，剩下的交给我们的 AI 来完成。"
  return "输入灵感，即刻创造！"
})
const agentIdeas = ["复刻视频广告", "故事视频", "动漫视频", "复刻爆款视频", "UGC视频广告", "解说视频", "音乐视频", "新闻视频"]

function openFormatMenu() {
  if (mode.value === "image") return
  openMenu.value = openMenu.value === "format" ? null : "format"
}

function openImageFormatMenu() {
  if (mode.value !== "image") return
  openMenu.value = openMenu.value === "imageFormat" ? null : "imageFormat"
}

function selectMode(nextMode: typeof mode.value) {
  mode.value = nextMode
  generationType.value = generationOptions.value[0]
  model.value = modelOptions.value[0]
  openMenu.value = null
  emit("mode-change", nextMode)
}

watch(() => props.initialMode, (nextMode) => selectMode(nextMode), { immediate: true })

async function submit() {
  if (!canGenerate.value) return
  isSubmitting.value = true
  const payload: GeneratePayload = {
    mode: mode.value,
    prompt: prompt.value,
    model: model.value,
    ratio: mode.value === "image" ? imageRatio.value : ratio.value,
    duration: mode.value === "image" ? undefined : duration.value,
    outputCount: mode.value === "image" ? imageCount.value : undefined,
  }
  try {
    await studioApi.createTask(payload)
  } finally {
    isSubmitting.value = false
  }
}
</script>

<template>
  <section class="composer-wrap" :class="{ compact }">
    <h1 v-if="!compact" class="home-title">
      <Sparkles :size="20" fill="currentColor" />
      {{ title }}
      <Sparkles :size="20" fill="currentColor" />
    </h1>

    <div v-if="!compact && showModeTabs" class="mode-row">
      <div class="mode-tabs">
        <button v-for="item in modes" :key="item.key" :class="{ active: mode === item.key }" @click="selectMode(item.key)">
          <component :is="item.icon" :size="28" />
          {{ item.label }}
        </button>
      </div>
    </div>

    <div class="composer">
      <div class="composer-input" :class="{ tall: compact }">
        <button class="upload" type="button"><Upload :size="20" /></button>
        <textarea v-model="prompt" name="prompt" aria-label="创作提示词" :placeholder="promptPlaceholder" />
      </div>
      <div class="composer-controls">
        <template v-if="mode === 'agent'">
          <div class="select-chip">
            <button class="chip" type="button" @click="openMenu = openMenu === 'type' ? null : 'type'">
              {{ generationType }}<ChevronDown :size="14" />
            </button>
            <div v-if="openMenu === 'type'" class="menu-pop">
              <button v-for="item in generationOptions" :key="item" @click="generationType = item; openMenu = null">{{ item }}</button>
            </div>
          </div>
          <button class="chip" type="button">风格</button>
          <button class="icon-chip" type="button" aria-label="高级设置"><Settings2 :size="16" /></button>
          <em>50 额度</em>
          <button class="generate" :disabled="!canGenerate" @click="submit">
            <Sparkles :size="16" />{{ isSubmitting ? "提交中" : `生成 ${cost}` }}
          </button>
        </template>
        <template v-else>
        <div v-if="mode === 'video'" class="select-chip">
          <button class="chip active" type="button" @click="openMenu = openMenu === 'mode' ? null : 'mode'">
            <Video :size="16" />视频<ChevronDown :size="14" />
          </button>
          <div v-if="openMenu === 'mode'" class="menu-pop">
            <button v-for="item in modes" :key="item.key" @click="selectMode(item.key); openMenu = null">{{ item.label }}</button>
          </div>
        </div>
        <div class="select-chip">
          <button class="chip" type="button" @click="openMenu = openMenu === 'type' ? null : 'type'">{{ generationType }}<ChevronDown :size="14" /></button>
          <div v-if="openMenu === 'type'" class="menu-pop">
            <button v-for="item in generationOptions" :key="item" @click="generationType = item; openMenu = null">{{ item }}</button>
          </div>
        </div>
        <div class="select-chip">
          <button class="chip" type="button" @click="openMenu = openMenu === 'model' ? null : 'model'">{{ model }} <span v-if="model.includes('Kling') || model.includes('GPT')">热门</span></button>
          <div v-if="openMenu === 'model'" class="menu-pop">
            <button v-for="item in modelOptions" :key="item" @click="model = item; openMenu = null">{{ item }}</button>
          </div>
        </div>
        <div v-if="mode !== 'image'" class="select-chip format-chip-group">
          <button class="chip format-value" type="button" @click="openFormatMenu"><Clock3 :size="15" />{{ duration }}s</button>
          <button class="chip format-value" type="button" @click="openFormatMenu">{{ quality }}</button>
          <button class="chip format-value" type="button" @click="openFormatMenu"><RectangleHorizontal :size="15" />{{ ratio }}</button>
          <div v-if="openMenu === 'format'" class="format-pop">
            <div class="format-section">
              <p>视频长度</p>
              <div class="format-options two">
                <button
                  v-for="item in formatOptions.duration"
                  :key="item"
                  :class="{ active: duration === item }"
                  type="button"
                  @click="duration = item"
                >
                  {{ item }}s
                </button>
              </div>
            </div>
            <div class="format-section">
              <p>分辨率</p>
              <div class="format-options">
                <button
                  v-for="item in formatOptions.quality"
                  :key="item"
                  :class="{ active: quality === item }"
                  type="button"
                  @click="quality = item"
                >
                  {{ item }}
                </button>
              </div>
            </div>
            <div class="format-section">
              <p>长宽比</p>
              <div class="format-options ratio-options">
                <button
                  v-for="item in formatOptions.ratio"
                  :key="item"
                  :class="{ active: ratio === item }"
                  type="button"
                  @click="ratio = item"
                >
                  <Square v-if="item === '1:1'" :size="17" />
                  <RectangleHorizontal v-else-if="item === '16:9' || item === '4:3'" :size="18" />
                  <Monitor v-else :size="17" />
                  {{ item }}
                </button>
              </div>
            </div>
          </div>
        </div>
        <div v-if="mode === 'image'" class="select-chip image-format-chip-group">
          <button class="chip image-format-value" type="button" @click="openImageFormatMenu">
            <Square :size="15" />{{ ratioLabel }}
          </button>
          <button class="chip image-format-value" type="button" @click="openImageFormatMenu">
            <ImageIcon :size="15" />{{ imageCount }}
          </button>
          <div v-if="openMenu === 'imageFormat'" class="format-pop image-format-pop">
            <div class="format-section">
              <p>长宽比</p>
              <div class="format-options image-ratio-options">
                <button
                  v-for="item in imageFormatOptions.ratio"
                  :key="item"
                  :class="{ active: imageRatio === item }"
                  type="button"
                  @click="imageRatio = item"
                >
                  <Square v-if="item === '1:1'" :size="17" />
                  <RectangleHorizontal v-else-if="item === '16:9' || item === '3:2' || item === '4:3'" :size="18" />
                  <Monitor v-else :size="17" />
                  {{ item }}
                </button>
              </div>
            </div>
            <div class="format-section">
              <p>输出数量</p>
              <div class="format-options image-count-options">
                <button
                  v-for="item in imageFormatOptions.count"
                  :key="item"
                  :class="{ active: imageCount === item }"
                  type="button"
                  @click="imageCount = item"
                >
                  {{ item }}
                </button>
              </div>
            </div>
          </div>
        </div>
        <button v-if="mode === 'image'" class="chip style-chip" type="button"><span />自动</button>
        <button class="icon-chip" type="button" aria-label="高级设置"><Settings2 :size="16" /></button>
        <em>50 额度</em>
        <button class="generate" :disabled="!canGenerate" @click="submit">
          <Sparkles :size="16" />{{ isSubmitting ? "提交中" : `生成 ${cost}` }}
        </button>
        </template>
      </div>
    </div>

    <div v-if="!compact && mode === 'agent'" class="home-agent-pills">
      <button v-for="idea in agentIdeas" :key="idea" type="button" @click="prompt = idea">{{ idea }}</button>
    </div>
  </section>
</template>
