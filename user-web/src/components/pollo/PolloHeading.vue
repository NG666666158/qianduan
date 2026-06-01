<script setup lang="ts">
defineProps<{
  eyebrow?: string
  title: string
  description?: string
}>()
</script>

<template>
  <div class="pollo-page-heading">
    <div>
      <p v-if="eyebrow" class="pollo-eyebrow">{{ eyebrow }}</p>
      <h1>{{ title }}</h1>
      <p v-if="description" class="pollo-heading-desc">{{ description }}</p>
    </div>
    <div v-if="$slots.actions" class="pollo-heading-actions">
      <slot name="actions" />
    </div>
  </div>
</template>
