<script setup lang="ts">
import { ref } from "vue"
import { Mic, Plus, Sparkles, Upload } from "lucide-vue-next"
import WorkspaceShell from "@/components/WorkspaceShell.vue"
import { media } from "@/data/workspace"

const voice = ref("富有感染力的女声")
const avatarTab = ref("全部")
const industry = ref("美妆")
const avatars = ["艾萨克", "凯莉", "玛雅", "内森", "凯瑟琳", "维多利亚", "詹姆斯", "罗伯特"]
const industryAvatars = ["迷人的埃琳娜", "活力的安娜", "精致的马特奥", "活力阿德里安", "海泽尔 海伦", "美丽的琳达", "化妆师艾米丽", "美妆博主"]
const industries = ["美妆", "健康与医疗", "包包和配饰", "家具和家电"]
</script>

<template>
  <WorkspaceShell>
    <section class="avatar-hero">
      <h1>超真实数字人视频，简单易上手</h1>
      <div class="workspace-card avatar-composer">
        <button class="chip active avatar-mode"><Sparkles :size="16" />数字人</button>
        <div class="avatar-prompt-stack">
          <div class="avatar-prompt-row">
            <strong>{{ voice }}</strong>
            <textarea placeholder="配音内容 输入你想听的内容或上传音频" />
            <button class="chip"><Upload :size="15" />上传音频</button>
          </div>
          <div class="avatar-prompt-row">
            <strong>画面表现（可选）</strong>
            <textarea placeholder="描述动作、情绪、镜头运动..." />
          </div>
        </div>
        <div class="create-controls avatar-controls">
          <button class="chip"><Mic :size="16" />{{ voice }}</button>
          <button class="chip">长视频</button>
          <button class="chip">720p</button>
          <button class="generate create-generate" disabled><Sparkles :size="16" />生成 8</button>
        </div>
      </div>
    </section>

    <section class="section-block avatar-public">
      <div class="filters">
        <button v-for="item in ['全部', '公共数字人', '我的数字人', '生成我的数字人']" :key="item" class="filter-pill" :class="{ active: avatarTab === item }" @click="avatarTab = item">{{ item }}</button>
      </div>
      <div class="avatar-rail">
        <button class="workspace-card create-avatar-card"><Plus :size="24" />生成我的数字人</button>
        <div v-for="name in avatars" :key="name" class="workspace-card persona-card">
          <img :src="media.avatar" alt="" />
          <footer><strong>{{ name }}</strong><button>使用数字人</button></footer>
        </div>
      </div>
    </section>

    <section class="section-block">
      <div class="filters tabs-line">
        <button v-for="item in industries" :key="item" class="filter-pill" :class="{ active: industry === item }" @click="industry = item">{{ item }}</button>
      </div>
      <h2>{{ industry }}</h2>
      <div class="avatar-rail avatar-wrap">
        <div v-for="name in industryAvatars" :key="name" class="workspace-card persona-card">
          <img :src="media.voice" alt="" />
          <footer><strong>{{ name }}</strong><button>使用数字人</button></footer>
        </div>
      </div>
    </section>
  </WorkspaceShell>
</template>
