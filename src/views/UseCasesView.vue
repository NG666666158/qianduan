<script setup lang="ts">
import WorkspaceShell from "@/components/WorkspaceShell.vue"
import { media } from "@/data/workspace"

const groups = [
  { title: "精选推荐", items: ["复刻视频广告", "用户生成内容广告视频", "产品视频", "将 Shopify URL 转换为视频", "Amazon视频网址", "Facebook广告视频", "推广视频", "客户证言视频"] },
  { title: "社交媒体", items: ["复刻爆款视频", "名人视频", "YouTube片尾视频", "循环视频", "不露脸视频", "跳舞女孩视频", "日常 Vlog", "动物短片"] },
  { title: "电子商务", items: ["复刻视频广告", "列表视频", "Amazon视频网址", "将 Shopify URL 转换为视频", "产品照片套件"] },
  { title: "市场营销人员", items: ["用户生成内容广告视频", "产品视频", "客户证言视频", "推广视频", "Facebook广告视频", "URL转视频广告", "照片转视频广告"] },
  { title: "电影制作", items: ["电影预告片视频", "预告片", "空镜头素材视频", "脚本转视频AI", "超级英雄视频", "视频蒙太奇"] },
  { title: "娱乐", items: ["名人传记视频", "游戏角色战斗视频", "猫猫工作视频", "动物视频", "恐怖视频", "搞笑视频"] },
]
</script>

<template>
  <WorkspaceShell>
    <div class="use-case-list">
      <section v-for="group in groups" :key="group.title" class="use-case-section">
        <h2>{{ group.title }}</h2>
        <div class="use-case-rail">
          <RouterLink v-for="(item, index) in group.items" :key="item" to="/create" class="use-case-card">
            <img :src="index % 2 ? media.marketing : media.video" alt="" />
            <span>{{ item }}</span>
          </RouterLink>
        </div>
      </section>
    </div>
  </WorkspaceShell>
</template>
