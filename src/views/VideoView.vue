<script setup lang="ts">
import { computed } from "vue"
import { ChevronRight, Infinity } from "lucide-vue-next"
import WorkspaceShell from "@/components/WorkspaceShell.vue"
import ComposerPanel from "@/components/ComposerPanel.vue"
import UiKit from "@/components/UiKit.vue"
import { templates, tools } from "@/data/workspace"

const videoTools = computed(() => tools.filter((tool) => ["画质", "增强", "编辑", "图生视频", "最新", "音频"].includes(tool.tag)))
</script>

<template>
  <WorkspaceShell>
    <ComposerPanel title="瞬间将您的愿景变为现实" initial-mode="video" :show-mode-tabs="false" />

    <div class="promo-strip">
      <span><Infinity :size="14" />10天无限制生成</span>
      <strong>解锁Pollo 2.5和Kling 3.0的无限使用权</strong>
      <RouterLink to="/pricing">获取无限 <ChevronRight :size="16" /></RouterLink>
      <button>x</button>
    </div>

    <section class="section-block hot-section">
      <h2>热门功能</h2>
      <UiKit kind="mediaRail" :media="templates" />
    </section>

    <section class="section-block">
      <div class="section-head">
        <h2>AI工具</h2>
        <RouterLink to="/tool">查看更多 <ChevronRight :size="16" /></RouterLink>
      </div>
      <UiKit kind="toolGrid" :tools="videoTools" />
    </section>
  </WorkspaceShell>
</template>
