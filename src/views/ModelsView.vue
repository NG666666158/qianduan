<script setup lang="ts">
import { ref } from "vue"
import { Bot, PlayCircle, Sparkles, Upload } from "lucide-vue-next"
import WorkspaceShell from "@/components/WorkspaceShell.vue"
import UiKit from "@/components/UiKit.vue"
import { media } from "@/data/workspace"

const active = ref("全部")
const ideas = ["复刻视频广告", "故事视频", "动漫视频", "复刻爆款视频", "UGC视频广告", "解说视频", "音乐视频", "新闻视频"]
const hot = ["Facebook广告视频", "URL转视频广告", "Amazon视频网址", "Shopify URL 转视频", "短广告视频", "照片转视频广告", "穿搭点评视频", "儿童故事视频"]
</script>

<template>
  <WorkspaceShell>
    <section class="agent-hero">
      <h1>Pollo 智能体</h1>
      <p>瞬间将创意转化为成片。无需任何剪辑。复制病毒式传播趋势，制作高转化率广告等等。专为创作者、营销人员和品牌打造。</p>
      <div class="workspace-card agent-composer">
        <div class="agent-editor">
          <textarea placeholder="分享你的创意想法，或上传素材/链接，剩下的交给 AI 来完成。" />
        </div>
        <div class="composer-controls agent-control-row">
          <button class="chip active"><Bot :size="16" />自动</button>
          <button class="chip">风格</button>
          <button class="icon-chip"><Upload :size="16" /></button>
          <button class="generate" disabled><Sparkles :size="16" />开始</button>
        </div>
      </div>
      <div class="idea-pills">
        <button v-for="item in ideas" :key="item">{{ item }}</button>
      </div>
    </section>

    <section class="section-block">
      <h2>热门功能</h2>
      <div class="agent-hot-rail">
        <button v-for="item in hot" :key="item" class="workspace-card agent-mini-card">
          <img :src="media.agent" alt="" />
          <strong>{{ item }}</strong>
        </button>
      </div>
    </section>

    <section class="section-block">
      <div class="section-head">
        <h2>灵感</h2>
        <div class="filters">
          <button v-for="item in ['全部', ...ideas.slice(0, 5)]" :key="item" class="filter-pill" :class="{ active: active === item }" @click="active = item">{{ item }}</button>
        </div>
      </div>
      <UiKit kind="toolGrid" :tools="ideas.slice(0, 8).map((title) => ({ title, description: '基于素材、链接和一句话需求生成完整视频。', image: media.agent, tag: '智能体', icon: Bot, to: '/agent' }))" />
    </section>

    <section class="section-block split-grid">
      <div class="workspace-card hero-card">
        <img :src="media.marketing" alt="" />
        <div class="hero-shade" />
        <div><p>Workflow</p><h2>一款智能体，无限视频创作可能</h2><span>从链接、商品图、脚本或一句话开始，自动拆解脚本、镜头、素材和导出规格。</span><UiKit kind="button"><PlayCircle :size="16" />免费试用智能体</UiKit></div>
      </div>
      <div class="workspace-card flow-card">
        <h2>AI 视频智能体工作流程</h2>
        <div v-for="item in ['步骤 1：选择智能体模式', '步骤 2：生成和调整', '步骤 3：下载并分享']" :key="item" class="flow-item">
          <Bot :size="18" /><div><strong>{{ item }}</strong><p>通过简单的聊天持续调整方向，直到可以发布。</p></div>
        </div>
      </div>
    </section>
  </WorkspaceShell>
</template>
