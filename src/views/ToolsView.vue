<script setup lang="ts">
import { computed, ref } from "vue"
import { ImageIcon, Video } from "lucide-vue-next"
import WorkspaceShell from "@/components/WorkspaceShell.vue"
import UiKit from "@/components/UiKit.vue"
import { tools } from "@/data/workspace"

const tab = ref("视频工具")
const filtered = computed(() => tools.filter((tool) => {
  const group = tab.value === "视频工具" ? tool.tag !== "图片" : ["图片", "抠像", "人像"].includes(tool.tag)
  return group
}))
</script>

<template>
  <WorkspaceShell>
    <section class="tool-page-head compact-tool-head">
      <div class="tool-tabs">
        <button :class="{ active: tab === '视频工具' }" @click="tab = '视频工具'"><Video :size="16" />视频工具</button>
        <button :class="{ active: tab === '图像工具' }" @click="tab = '图像工具'"><ImageIcon :size="16" />图像工具</button>
      </div>
    </section>

    <div class="official-tool-grid">
      <RouterLink v-for="tool in filtered" :key="tool.title" :to="tool.to || '/create'" class="official-tool-card">
        <div class="official-tool-image">
          <img :src="tool.image" alt="" />
          <button>使用此工具</button>
        </div>
        <strong>{{ tool.title }}</strong>
      </RouterLink>
    </div>
  </WorkspaceShell>
</template>
