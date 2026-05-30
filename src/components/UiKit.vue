<script setup lang="ts">
import { RouterLink } from "vue-router"
import { ChevronRight, Play } from "lucide-vue-next"
import type { MediaItem, StatItem, ToolItem } from "@/types"

defineProps<{
  kind?: "button" | "stats" | "mediaRail" | "toolGrid"
  to?: string
  stats?: StatItem[]
  media?: MediaItem[]
  tools?: ToolItem[]
}>()
</script>

<template>
  <RouterLink v-if="kind === 'button' && to" :to="to" class="pink-button"><slot /></RouterLink>
  <button v-else-if="kind === 'button'" class="pink-button"><slot /></button>

  <div v-else-if="kind === 'stats'" class="stats-grid">
    <div v-for="item in stats" :key="item.label" class="stat-card">
      <p>{{ item.label }}</p>
      <strong :class="item.tone">{{ item.value }}</strong>
    </div>
  </div>

  <div v-else-if="kind === 'mediaRail'" class="media-rail">
    <RouterLink v-for="item in media" :key="item.title" :to="item.to || '/marketing-studio'" class="media-card">
      <img :src="item.image" alt="" />
      <div class="media-shade" />
      <span v-if="item.tag" class="media-tag">{{ item.tag }}</span>
      <ChevronRight class="media-chevron" :size="16" />
      <Play class="media-play" :size="20" fill="currentColor" />
      <div class="media-text">
        <p v-if="item.subtitle">{{ item.subtitle }}</p>
        <h3>{{ item.title }}</h3>
      </div>
    </RouterLink>
  </div>

  <div v-else-if="kind === 'toolGrid'" class="tool-grid">
    <RouterLink v-for="tool in tools" :key="tool.title" :to="tool.to || '/tool'" class="tool-card">
      <div class="tool-image">
        <img :src="tool.image" alt="" />
        <div class="tool-shade" />
        <span class="tool-tag"><component :is="tool.icon" :size="14" />{{ tool.tag }}</span>
        <span class="try-now">立即试用</span>
      </div>
      <div class="tool-copy">
        <h3>{{ tool.title }}</h3>
        <p>{{ tool.description }}</p>
      </div>
    </RouterLink>
  </div>

  <div v-else class="workspace-card">
    <slot />
  </div>
</template>
