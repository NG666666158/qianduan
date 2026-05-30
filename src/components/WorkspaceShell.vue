<script setup lang="ts">
import { RouterLink, useRoute } from "vue-router"
import { Gift, Menu } from "lucide-vue-next"
import { bottomNav, navGroups } from "@/data/workspace"
import type { NavItem } from "@/types"

const route = useRoute()
const isActive = (item: NavItem) => {
  const path = item.to.split("?")[0]
  if (item.match) return item.match.includes(route.path)
  return route.path === path
}
</script>

<template>
  <main class="workspace">
    <header class="topbar">
      <RouterLink to="/" class="brand">
        <span>Studio</span><span class="brand-dot">.ai</span>
      </RouterLink>
      <div class="top-actions">
        <RouterLink to="/login" class="login-link">登录</RouterLink>
        <RouterLink to="/create" class="start-link">免费开始</RouterLink>
        <button class="menu" aria-label="菜单"><Menu :size="20" /></button>
      </div>
    </header>

    <aside class="sidebar">
      <nav class="sidebar-nav">
        <div class="nav-main">
          <section v-for="(group, index) in navGroups" :key="index" class="nav-group" :class="{ divided: index > 0 }">
            <p v-if="group.label" class="nav-label">{{ group.label }}</p>
            <RouterLink
              v-for="item in group.items"
              :key="item.label"
              :to="item.to"
              class="nav-link"
              :class="{ active: isActive(item) }"
            >
              <component :is="item.icon" :size="16" />
              <span>{{ item.label }}</span>
            </RouterLink>
          </section>
        </div>

        <section class="nav-bottom">
          <RouterLink
            v-for="item in bottomNav"
            :key="item.label"
            :to="item.to"
            class="nav-link"
            :class="{ active: isActive(item) }"
          >
            <component :is="item.icon" :size="16" />
            <span>{{ item.label }}</span>
          </RouterLink>
          <RouterLink to="/pricing" class="referral">
            <span class="new-badge">最新</span>
            <strong><Gift :size="16" />推荐有礼</strong>
            <small>获得300额度!</small>
          </RouterLink>
        </section>
      </nav>
    </aside>

    <section class="workspace-content">
      <div class="workspace-inner">
        <slot />
      </div>
    </section>
  </main>
</template>
