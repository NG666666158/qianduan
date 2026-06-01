<script setup lang="ts">
import { RouterLink } from "vue-router"
import { ChevronRight, Play } from "lucide-vue-next"
import type { PolloMediaItem, PolloStaticToolItem } from "@/types/pollo"

defineProps<{
  kind?: "button" | "mediaRail" | "toolGrid"
  to?: string
  media?: PolloMediaItem[]
  tools?: PolloStaticToolItem[]
}>()
</script>

<template>
  <RouterLink v-if="kind === 'button' && to" :to="to" class="pollo-pink-button"><slot /></RouterLink>
  <button v-else-if="kind === 'button'" class="pollo-pink-button"><slot /></button>

  <div v-else-if="kind === 'mediaRail'" class="pollo-media-rail">
    <RouterLink v-for="item in media" :key="item.title" :to="item.to || '/tool'" class="pollo-media-card">
      <img :src="item.image" alt="" />
      <div class="pollo-media-shade" />
      <span v-if="item.tag" class="pollo-media-tag">{{ item.tag }}</span>
      <ChevronRight class="pollo-media-chevron" :size="16" />
      <Play class="pollo-media-play" :size="20" fill="currentColor" />
      <div class="pollo-media-text">
        <p v-if="item.subtitle">{{ item.subtitle }}</p>
        <h3>{{ item.title }}</h3>
      </div>
    </RouterLink>
  </div>

  <div v-else-if="kind === 'toolGrid'" class="pollo-tool-grid">
    <RouterLink v-for="tool in tools" :key="tool.title" :to="tool.to || '/tool'" class="pollo-tool-card">
      <div class="pollo-tool-image">
        <img :src="tool.image" alt="" />
        <div class="pollo-tool-shade" />
        <span class="pollo-tool-tag"><component :is="tool.icon" :size="14" />{{ tool.tag }}</span>
        <span class="pollo-try-now">立即试用</span>
      </div>
      <div class="pollo-tool-copy">
        <h3>{{ tool.title }}</h3>
        <p>{{ tool.description }}</p>
      </div>
    </RouterLink>
  </div>

  <div v-else class="pollo-workspace-card">
    <slot />
  </div>
</template>
