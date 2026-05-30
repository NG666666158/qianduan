<script setup lang="ts">
import { ref } from "vue"
import { Download, FolderPlus, Trash2 } from "lucide-vue-next"
import WorkspaceShell from "@/components/WorkspaceShell.vue"
import UiKit from "@/components/UiKit.vue"

const tab = ref("全部")
const selected = ref(0)
</script>

<template>
  <WorkspaceShell>
    <section class="assets-head">
      <h1>资产</h1>
      <div class="asset-mode-tabs">
        <button class="active">资产</button>
        <button>智能体</button>
        <button>数字人</button>
      </div>
    </section>

    <div class="filters">
      <button v-for="item in ['全部', '图片', '视频', '音频']" :key="item" class="filter-pill" :class="{ active: tab === item }" @click="tab = item">{{ item }}</button>
    </div>

    <div class="asset-toolbar workspace-card">
      <span>收藏夹</span>
      <em>已选择 {{ selected }} item 个</em>
      <button><Trash2 :size="15" />删除</button>
      <button><FolderPlus :size="15" />添加到收藏夹</button>
      <button><Download :size="15" />下载</button>
      <button @click="selected = selected ? 0 : 1">选择</button>
      <select><option>全部</option><option>最新</option><option>收藏夹</option></select>
    </div>

    <div class="workspace-card empty-state official-empty">
      <img src="https://cdn.pollo.ai/prod/public/images/empty.png" alt="" />
      <h2>哎呀！看来你还没有生成任何内容。</h2>
      <UiKit kind="button" to="/create">立即创建视频</UiKit>
    </div>
  </WorkspaceShell>
</template>
