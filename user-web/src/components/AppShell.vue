<script setup lang="ts">
import PolloHeading from "@/components/pollo/PolloHeading.vue"
import PolloShell from "@/components/pollo/PolloShell.vue"

withDefaults(
  defineProps<{
    title?: string
    description?: string
  }>(),
  {},
)
</script>

<template>
  <PolloShell>
    <PolloHeading v-if="title" :title="title" :description="description" />
    <slot />
  </PolloShell>
</template>
