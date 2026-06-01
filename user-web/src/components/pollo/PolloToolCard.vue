<script setup lang="ts">
import { RouterLink } from "vue-router"
import { ArrowRight, Sparkles, Zap } from "lucide-vue-next"
import { DEFAULT_TOOL_COVER_URL, type PolloToolCardModel } from "@/adapters/toolPresentationAdapter"

defineProps<{
  tool: PolloToolCardModel
}>()

function handleCoverError(event: Event) {
  const image = event.target as HTMLImageElement | null
  if (!image || image.dataset.fallbackApplied === "1") return
  image.dataset.fallbackApplied = "1"
  image.src = DEFAULT_TOOL_COVER_URL
}
</script>

<template>
  <article class="pollo-official-tool-card">
    <div class="pollo-official-tool-image">
      <img :src="tool.image" :alt="tool.title" @error="handleCoverError" />
      <span class="pollo-tool-tag"><Sparkles :size="14" />{{ tool.tag }}</span>
      <RouterLink :to="tool.useTo" class="pollo-use-tool">
        使用此工具
        <ArrowRight :size="13" />
      </RouterLink>
    </div>
    <div class="pollo-official-tool-copy">
      <RouterLink :to="tool.to">{{ tool.title }}</RouterLink>
      <p>{{ tool.description }}</p>
      <span><Zap :size="13" />{{ tool.costLabel }}</span>
    </div>
  </article>
</template>
