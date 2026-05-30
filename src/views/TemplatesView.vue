<script setup lang="ts">
import { ref } from "vue"
import { Megaphone, PackageCheck, PlaySquare, Sparkles, Upload } from "lucide-vue-next"
import WorkspaceShell from "@/components/WorkspaceShell.vue"
import ComposerPanel from "@/components/ComposerPanel.vue"
import UiKit from "@/components/UiKit.vue"
import { media } from "@/data/workspace"

const creationModes = ["URL转视频广告", "照片转视频广告", "脚本转视频广告", "UGC视频广告", "复刻视频广告"]
const categories = ["UGC", "精彩瞬间", "试穿", "电视广告", "开箱", "产品发布", "教程", "问题与解决方案", "前后对比", "卖点"]
const active = ref("UGC")
const cards = Array.from({ length: 12 }, (_, index) => ({ title: `${active.value} 模板 ${index + 1}`, image: index % 2 ? media.product : media.marketing }))
</script>

<template>
  <WorkspaceShell>
    <section class="marketing-hero">
      <h1>制作更好卖、更好投的视频广告</h1>
      <div class="marketing-mode-grid">
        <button v-for="item in creationModes" :key="item" class="workspace-card marketing-mode-card">{{ item }}</button>
      </div>
      <div class="filters center-filters">
        <button v-for="item in categories" :key="item" class="filter-pill" :class="{ active: active === item }" @click="active = item">{{ item }}</button>
      </div>
    </section>

    <section class="section-block marketing-template-section">
      <h2>{{ active }}</h2>
      <div class="template-grid">
        <div v-for="(item, index) in cards" :key="index" class="workspace-card effect-card">
          <img :src="item.image" alt="" />
          <div class="preview-shade" />
          <button>立即试用</button>
          <strong>{{ item.title }}</strong>
        </div>
      </div>
    </section>

    <section class="section-block marketing-sticky-section">
      <div class="workspace-card marketing-bottom">
        <div class="quick-tabs">
          <button class="active"><PlaySquare :size="16" />视频</button>
          <button><Sparkles :size="16" />智能体</button>
        </div>
        <div class="upload-row">
          <button><Upload :size="16" />产品</button>
          <button><Upload :size="16" />数字人</button>
        </div>
        <ComposerPanel compact />
      </div>
    </section>

    <section class="section-block split-grid">
      <div class="workspace-card flow-item"><PackageCheck :size="20" /><div><strong>商品素材</strong><p>产品图、卖点、价格、促销信息。</p></div></div>
      <div class="workspace-card flow-item"><Megaphone :size="20" /><div><strong>渠道目标</strong><p>短视频、广告投放、店铺主图和落地页。</p></div></div>
    </section>
  </WorkspaceShell>
</template>
