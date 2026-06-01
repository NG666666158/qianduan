<script setup lang="ts">
import { RouterLink } from "vue-router"
import { Play } from "lucide-vue-next"
import type { PolloMediaItem } from "@/types/pollo"

defineProps<{
  item: PolloMediaItem
}>()
</script>

<template>
  <RouterLink :to="item.to || '/tool'" class="pollo-media-card">
    <img :src="item.image" :alt="item.title" />
    <div class="pollo-media-shade" />
    <span v-if="item.tag" class="pollo-media-tag">{{ item.tag }}</span>
    <Play class="pollo-media-play" :size="20" fill="currentColor" />
    <div class="pollo-media-text">
      <p v-if="item.subtitle">{{ item.subtitle }}</p>
      <h3>{{ item.title }}</h3>
    </div>
  </RouterLink>
</template>
