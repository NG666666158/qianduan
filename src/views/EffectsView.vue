<script setup lang="ts">
import { ref } from "vue"
import { Wand2 } from "lucide-vue-next"
import WorkspaceShell from "@/components/WorkspaceShell.vue"
import UiKit from "@/components/UiKit.vue"
import { effectCategories, effects, media } from "@/data/workspace"

const active = ref(effectCategories[0])
const featured = [
  { title: "感受高速自由落体的刺激", image: media.effects, to: "/video-effects", tag: "热门" },
  { title: "像舞台巨星一样滑步", image: media.video, to: "/video-effects", tag: "动作" },
  { title: "逼真的动作人偶展示", image: media.avatar, to: "/video-effects", tag: "Visual" },
  { title: "试试爆款舞蹈", image: media.marketing, to: "/video-effects", tag: "病毒性" },
]
</script>

<template>
  <WorkspaceShell>
    <div class="effect-tabs-top">
      <RouterLink class="active" to="/video-effects">视频特效</RouterLink>
      <RouterLink to="/image">图片特效</RouterLink>
    </div>

    <UiKit kind="mediaRail" :media="featured" />

    <section class="section-block">
      <div class="filters effect-tabs">
        <button v-for="item in effectCategories" :key="item" class="filter-pill" :class="{ active: active === item }" @click="active = item">{{ item }}</button>
      </div>
      <h2>{{ active }}</h2>
      <div class="template-grid">
        <div v-for="item in effects" :key="item.title" class="workspace-card effect-card">
          <img :src="item.image" alt="" />
          <div class="preview-shade" />
          <span>{{ item.subtitle }}</span>
          <button><Wand2 :size="14" />生成类似视频</button>
          <strong>{{ item.title }}</strong>
        </div>
      </div>
      <RouterLink class="view-all" to="/video-effects">查看所有 {{ active }} 效果</RouterLink>
    </section>
  </WorkspaceShell>
</template>
