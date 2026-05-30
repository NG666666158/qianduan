<script setup lang="ts">
import { computed, ref } from "vue"
import { Bot, ChevronRight, ImageIcon, Infinity, Scissors, Sparkles, Wand2 } from "lucide-vue-next"
import WorkspaceShell from "@/components/WorkspaceShell.vue"
import ComposerPanel from "@/components/ComposerPanel.vue"
import UiKit from "@/components/UiKit.vue"
import { media, tools } from "@/data/workspace"
import type { MediaItem, ToolItem } from "@/types"

type HomeMode = "video" | "image" | "agent"

const hotCards = [
  { title: "POLLO DYNAMIC", subtitle: "图像生成视频", image: "/pollo-assets/feature-video-tools.png", to: "/video", tag: "热门" },
  { title: "MARKETING STUDIO", subtitle: "商品广告", image: "/pollo-assets/feature-marketing.jpg", to: "/marketing-studio", tag: "营销" },
  { title: "视频工具", subtitle: "效率工具", image: "/pollo-assets/feature-ai-transform.png", to: "/tool", tag: "工具" },
  { title: "视频特效", subtitle: "爆款玩法", image: "/pollo-assets/feature-video-effects.png", to: "/video-effects", tag: "特效" },
  { title: "AI转型", subtitle: "风格迁移", image: "/pollo-assets/tool-agent.png", to: "/agent", tag: "智能体" },
]

const exploreCards = [
  { title: "AI视频生成器", subtitle: "文生/图生视频", image: "/pollo-assets/tool-ai-video.jpg", to: "/video", tag: "视频" },
  { title: "文生视频AI", subtitle: "文本到镜头", image: "/pollo-assets/feature-ai-transform.png", to: "/video", tag: "文本" },
  { title: "图生视频AI", subtitle: "图片动画化", image: "/pollo-assets/feature-gpt-image.jpg", to: "/video", tag: "图片" },
  { title: "动作模仿", subtitle: "模仿参考动作", image: "/pollo-assets/feature-video-effects.png", to: "/video-effects", tag: "特效" },
]

const imageHotCards: MediaItem[] = [
  { title: "图像工具", subtitle: "编辑、增强、擦除", image: media.editor, to: "/tool", tag: "图片" },
  { title: "图片特效", subtitle: "一键生成爆款图片", image: media.style, to: "/video-effects", tag: "特效" },
]

const agentHotCards: MediaItem[] = [
  { title: "MARKETING STUDIO", subtitle: "营销工作室", image: media.marketing, to: "/marketing-studio", tag: "智能体" },
  { title: "Facebook广告视频", subtitle: "投放素材", image: media.product, to: "/marketing-studio", tag: "广告" },
  { title: "URL转视频广告", subtitle: "链接生成脚本", image: media.agent, to: "/agent", tag: "URL" },
  { title: "复刻爆款视频", subtitle: "拆解与再创作", image: media.effects, to: "/agent", tag: "热门" },
  { title: "UGC视频广告", subtitle: "自然口播素材", image: media.avatar, to: "/agent", tag: "UGC" },
]

const imageTools: ToolItem[] = [
  { title: "图像升级器", description: "提升分辨率、细节和清晰度。", image: media.style, tag: "增强", icon: Sparkles, to: "/image" },
  { title: "背景去除器", description: "自动抠出主体并获得透明背景。", image: media.editor, tag: "抠图", icon: Scissors, to: "/image" },
  { title: "照片换脸", description: "替换人像表情与身份，生成创意图片。", image: media.avatar, tag: "人像", icon: ImageIcon, to: "/image" },
  { title: "魔法橡皮擦", description: "擦除图片中的物体、水印和杂乱元素。", image: media.effects, tag: "编辑", icon: Wand2, to: "/image" },
  { title: "AI背景更换器", description: "快速替换产品或人物所处场景。", image: media.product, tag: "背景", icon: ImageIcon, to: "/image" },
  { title: "AI图像生成器", description: "生成海报、产品图、角色和封面。", image: media.image, tag: "生成", icon: Sparkles, to: "/image" },
  { title: "AI人脸增强器", description: "修复低清人像并增强五官质感。", image: media.lip, tag: "修复", icon: ImageIcon, to: "/image" },
  { title: "AI水印去除器", description: "清理图片上的文字、标识和遮挡。", image: media.transform, tag: "清理", icon: Scissors, to: "/image" },
]

const agentTools: ToolItem[] = [
  { title: "营销工作室", description: "把商品、链接和卖点整理成可投放视频。", image: media.marketing, tag: "营销", icon: Bot, to: "/marketing-studio" },
  { title: "复刻视频广告", description: "分析参考视频并生成相似节奏的脚本。", image: media.agent, tag: "复刻", icon: Bot, to: "/agent" },
  { title: "故事视频", description: "自动组织人物、场景和分镜叙事。", image: media.video, tag: "故事", icon: Sparkles, to: "/agent" },
  { title: "UGC视频广告", description: "生成自然口播、真人感强的广告脚本。", image: media.avatar, tag: "UGC", icon: Bot, to: "/agent" },
]

const activeMode = ref<HomeMode>("video")

const homeContent = computed(() => {
  if (activeMode.value === "image") {
    return {
      promo: {
        badge: "365天无限制生成",
        text: "无限畅用Nano Banana 2与GPT Image 2",
        cta: "解锁无限",
      },
      hot: imageHotCards,
      toolTitle: "图像工具",
      toolLink: "/tool",
      tools: imageTools,
      exploreTitle: "探索更多图片玩法",
      explore: [
        { title: "AI图像生成器", subtitle: "文生/图生图像", image: media.image, to: "/image", tag: "图片" },
        { title: "背景去除器", subtitle: "自动抠图", image: media.editor, to: "/image", tag: "工具" },
        { title: "照片换脸", subtitle: "人像创作", image: media.avatar, to: "/image", tag: "人像" },
        { title: "魔法橡皮擦", subtitle: "清除多余元素", image: media.effects, to: "/image", tag: "编辑" },
      ],
    }
  }

  if (activeMode.value === "agent") {
    return {
      promo: null,
      hot: agentHotCards,
      toolTitle: "面向营销人员",
      toolLink: "/marketing-studio",
      tools: agentTools,
      exploreTitle: "面向创作者",
      explore: [
        { title: "故事视频", subtitle: "一键生成叙事短片", image: media.video, to: "/agent", tag: "故事" },
        { title: "动漫视频", subtitle: "角色与场景创作", image: media.style, to: "/agent", tag: "动漫" },
        { title: "解说视频", subtitle: "脚本到画面", image: media.voice, to: "/agent", tag: "解说" },
        { title: "新闻视频", subtitle: "自动结构化信息", image: media.transform, to: "/agent", tag: "新闻" },
      ],
    }
  }

  return {
    promo: {
      badge: "10天无限制生成",
      text: "解锁Pollo 2.5和Kling 3.0的无限使用权",
      cta: "获取无限",
    },
    hot: hotCards,
    toolTitle: "AI工具",
    toolLink: "/tool",
    tools: tools.slice(0, 8),
    exploreTitle: "探索更多 AI 功能",
    explore: exploreCards,
  }
})
</script>

<template>
  <WorkspaceShell>
    <ComposerPanel @mode-change="activeMode = $event" />

    <div v-if="homeContent.promo" class="promo-strip">
      <span><Infinity :size="14" />{{ homeContent.promo.badge }}</span>
      <strong>{{ homeContent.promo.text }}</strong>
      <RouterLink to="/pricing">{{ homeContent.promo.cta }} <ChevronRight :size="16" /></RouterLink>
      <button>x</button>
    </div>

    <section class="section-block hot-section">
      <h2>热门功能</h2>
      <UiKit kind="mediaRail" :media="homeContent.hot" />
    </section>

    <section class="section-block">
      <div class="section-head">
        <h2>{{ homeContent.toolTitle }}</h2>
        <RouterLink :to="homeContent.toolLink">查看更多 <ChevronRight :size="16" /></RouterLink>
      </div>
      <UiKit kind="toolGrid" :tools="homeContent.tools" />
    </section>

    <section class="section-block">
      <div class="section-head">
        <h2>{{ homeContent.exploreTitle }}</h2>
        <RouterLink to="/use-cases">查看更多 <ChevronRight :size="16" /></RouterLink>
      </div>
      <UiKit kind="mediaRail" :media="homeContent.explore" />
    </section>
  </WorkspaceShell>
</template>
