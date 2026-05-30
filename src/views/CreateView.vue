<script setup lang="ts">
import { ref } from "vue"
import { Bot, ChevronDown, ImageIcon, Mic, Monitor, RectangleHorizontal, Settings2, Sparkles, Square, Star, Upload, Video, Wand2 } from "lucide-vue-next"
import WorkspaceShell from "@/components/WorkspaceShell.vue"

const filters = ["全部", "图片", "视频", "音频"]
const active = ref("全部")
const filterOpen = ref(false)

const createModes = [
  { label: "视频", icon: Video },
  { label: "图片", icon: ImageIcon },
  { label: "数字人", icon: Bot },
  { label: "音频", icon: Mic },
]

const shortcutTabs = [
  { label: "工具", icon: Wand2 },
  { label: "特效", icon: Sparkles },
  { label: "转场", icon: RectangleHorizontal },
  { label: "运镜", icon: Video },
]

const createMode = ref("视频")
const duration = ref(5)
const quality = ref("480p")
const ratio = ref("16:9")
const formatOpen = ref(false)
const formatOptions = {
  duration: [5, 10],
  quality: ["480p", "720p", "1080p"],
  ratio: ["16:9", "9:16", "4:3", "3:4", "1:1"],
}
</script>

<template>
  <WorkspaceShell>
    <div class="create-layout create-simple-layout">
      <div class="create-history">
        <div class="create-top-controls">
          <div class="select-chip">
            <button class="chip" type="button" @click="filterOpen = !filterOpen">
              {{ active }} <ChevronDown :size="14" />
            </button>
            <div v-if="filterOpen" class="menu-pop create-filter-pop">
              <button v-for="item in filters" :key="item" @click="active = item; filterOpen = false">{{ item }}</button>
            </div>
          </div>
          <button class="chip" type="button"><Star :size="15" />收藏夹</button>
        </div>

        <div class="create-empty-state">
          <div class="create-empty-icon"><Video :size="44" fill="currentColor" /></div>
          <p>哎呀！看来你还没有生成任何内容。</p>
        </div>
      </div>

      <div class="create-float create-simple-float">
        <div class="create-shortcuts">
          <button v-for="item in shortcutTabs" :key="item.label" type="button">
            <component :is="item.icon" :size="15" />
            {{ item.label }}
          </button>
        </div>

        <div class="create-mode-rail">
          <button
            v-for="item in createModes"
            :key="item.label"
            :class="{ active: createMode === item.label }"
            :aria-label="item.label"
            :title="item.label"
            @click="createMode = item.label"
          >
            <component :is="item.icon" :size="17" />
          </button>
        </div>

        <div class="workspace-card create-composer-card">
          <div class="create-editor">
            <button class="upload create-upload" type="button"><Upload :size="20" /></button>
            <textarea name="createPrompt" aria-label="生成提示词" placeholder="输入灵感，即刻创造！" />
          </div>

          <div class="create-controls">
            <button class="chip" type="button"><Video :size="16" />文本/图像生视频 <ChevronDown :size="14" /></button>
            <button class="chip" type="button">Pollo 2.0 <Sparkles :size="14" /></button>
            <span class="control-divider" />
            <div class="select-chip format-chip-group">
              <button class="chip format-value" type="button" @click="formatOpen = !formatOpen">{{ duration }}s</button>
              <button class="chip format-value" type="button" @click="formatOpen = !formatOpen">{{ quality }}</button>
              <button class="chip format-value" type="button" @click="formatOpen = !formatOpen"><RectangleHorizontal :size="15" />{{ ratio }}</button>
              <div v-if="formatOpen" class="format-pop">
                <div class="format-section">
                  <p>视频长度</p>
                  <div class="format-options two">
                    <button v-for="item in formatOptions.duration" :key="item" :class="{ active: duration === item }" type="button" @click="duration = item">{{ item }}s</button>
                  </div>
                </div>
                <div class="format-section">
                  <p>分辨率</p>
                  <div class="format-options">
                    <button v-for="item in formatOptions.quality" :key="item" :class="{ active: quality === item }" type="button" @click="quality = item">{{ item }}</button>
                  </div>
                </div>
                <div class="format-section">
                  <p>长宽比</p>
                  <div class="format-options ratio-options">
                    <button v-for="item in formatOptions.ratio" :key="item" :class="{ active: ratio === item }" type="button" @click="ratio = item">
                      <Square v-if="item === '1:1'" :size="17" />
                      <RectangleHorizontal v-else-if="item === '16:9' || item === '4:3'" :size="18" />
                      <Monitor v-else :size="17" />
                      {{ item }}
                    </button>
                  </div>
                </div>
              </div>
            </div>
            <button class="icon-chip" type="button" aria-label="高级设置"><Settings2 :size="16" /></button>
            <button class="generate create-generate" disabled><Sparkles :size="16" />生成 30</button>
          </div>
        </div>
      </div>
    </div>
  </WorkspaceShell>
</template>
