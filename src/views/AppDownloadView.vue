<script setup lang="ts">
import { Apple, Download, Smartphone } from "lucide-vue-next"
import { media } from "@/data/workspace"
</script>

<template>
  <main class="download-page">
    <header class="download-header">
      <RouterLink to="/" class="brand"><span>Studio</span><span class="brand-dot">.ai</span></RouterLink>
      <nav>
        <RouterLink to="/agent">智能体</RouterLink>
        <RouterLink to="/api-platform/explore">API</RouterLink>
        <RouterLink to="/pricing">价格</RouterLink>
        <RouterLink to="/login">登录</RouterLink>
        <RouterLink class="download-cta" to="/create">免费开始</RouterLink>
      </nav>
    </header>

    <section class="download-hero">
      <div>
        <h1>下载Studio AI App</h1>
        <p>随时随地开始创作。在 iOS 或 Android 上使用所有最佳的视频、图像、智能体模型及工具。</p>
        <div class="store-buttons">
          <a><Apple :size="18" />App Store</a>
          <a><Smartphone :size="18" />Google Play</a>
          <a><Download :size="18" />APK</a>
        </div>
      </div>
      <img :src="media.marketing" alt="" />
    </section>
  </main>
</template>
