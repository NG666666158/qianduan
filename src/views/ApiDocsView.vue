<script setup lang="ts">
import { ref } from "vue"
import { Activity, Code2, Copy, KeyRound, Webhook } from "lucide-vue-next"
import WorkspaceShell from "@/components/WorkspaceShell.vue"
import UiKit from "@/components/UiKit.vue"
import { apiModels } from "@/data/workspace"

const tab = ref("发现")
const tabs = ["发现", "文档", "API 密钥", "历史", "网络钩子", "价格", "联系"]
const codeSample = `const response = await fetch("/api/tasks", {
  method: "POST",
  headers: {
    Authorization: "Bearer STUDIO_API_KEY",
    "Content-Type": "application/json"
  },
  body: JSON.stringify({
    mode: "video",
    model: "pollo-2.0",
    prompt: "A cinematic product video",
    ratio: "16:9"
  })
});`
</script>

<template>
  <WorkspaceShell>
    <div class="api-tabs">
      <button v-for="item in tabs" :key="item" :class="{ active: tab === item }" @click="tab = item">{{ item }}</button>
    </div>

    <section v-if="tab === '发现'" class="section-block first-block">
      <h2>特色模型</h2>
      <div class="api-model-grid">
        <div v-for="model in apiModels" :key="model.name" class="workspace-card api-model-card">
          <img :src="model.image" alt="" />
          <div>
            <p>{{ model.provider }}/</p>
            <h3>{{ model.name }}</h3>
            <span v-for="type in model.type" :key="type">{{ type }}</span>
            <p>{{ model.description }}</p>
          </div>
        </div>
      </div>
    </section>

    <section v-else class="section-block split-grid first-block">
      <div class="workspace-card flow-card">
        <h2>{{ tab }}</h2>
        <div class="flow-item"><KeyRound :size="18" /><div><strong>密钥管理</strong><p>创建、轮换和禁用项目 API Key。</p></div></div>
        <div class="flow-item"><Webhook :size="18" /><div><strong>Webhook</strong><p>生成完成后回调你的业务服务。</p></div></div>
        <div class="flow-item"><Activity :size="18" /><div><strong>历史日志</strong><p>查看请求、耗时、错误码和消耗。</p></div></div>
      </div>
      <div class="workspace-card code-card">
        <header><span><Code2 :size="16" />Node.js 示例</span><button><Copy :size="14" />复制</button></header>
        <pre><code>{{ codeSample }}</code></pre>
      </div>
    </section>

    <section class="section-block">
      <h2>后端接口预留</h2>
      <UiKit kind="stats" :stats="[
        { label: '/api/tasks', value: '生成任务' },
        { label: '/api/assets', value: '资产列表' },
        { label: '/api/models', value: '模型发现' },
        { label: '/api/webhooks', value: '回调配置', tone: 'pink-text' }
      ]" />
    </section>
  </WorkspaceShell>
</template>
