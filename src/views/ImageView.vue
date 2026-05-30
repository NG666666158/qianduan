<script setup lang="ts">
import { computed } from "vue"
import { ChevronRight, Infinity } from "lucide-vue-next"
import WorkspaceShell from "@/components/WorkspaceShell.vue"
import ComposerPanel from "@/components/ComposerPanel.vue"
import UiKit from "@/components/UiKit.vue"
import { media, tools } from "@/data/workspace"

const imageHot = [
  { title: "图像工具", subtitle: "AI修图", image: media.editor, to: "/tool", tag: "工具" },
  { title: "图片特效", subtitle: "热门玩法", image: media.effects, to: "/video-effects", tag: "特效" },
  { title: "GPT Image 2", subtitle: "商业图", image: media.image, to: "/api-platform/explore", tag: "模型" },
  { title: "产品照片", subtitle: "电商", image: media.product, to: "/marketing-studio", tag: "营销" },
]
const imageTools = computed(() => tools.filter((tool) => ["图片", "抠像", "编辑", "人像"].includes(tool.tag)))
</script>

<template>
  <WorkspaceShell>
    <ComposerPanel title="创作你的下一部杰作" initial-mode="image" :show-mode-tabs="false" />

    <div class="promo-strip image-promo">
      <span><Infinity :size="14" />365天无限制生成</span>
      <strong>无限畅用Nano Banana 2与GPT Image 2</strong>
      <RouterLink to="/pricing">获取无限 <ChevronRight :size="16" /></RouterLink>
      <button>x</button>
    </div>

    <section class="section-block hot-section">
      <h2>热门功能</h2>
      <UiKit kind="mediaRail" :media="imageHot" />
    </section>

    <section class="section-block">
      <div class="section-head">
        <h2>图像工具</h2>
        <RouterLink to="/tool">查看更多 <ChevronRight :size="16" /></RouterLink>
      </div>
      <UiKit kind="toolGrid" :tools="imageTools" />
    </section>
  </WorkspaceShell>
</template>
