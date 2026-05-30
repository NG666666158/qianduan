import { createRouter, createWebHistory } from "vue-router"
import HomeView from "@/views/HomeView.vue"
import CreateView from "@/views/CreateView.vue"
import VideoView from "@/views/VideoView.vue"
import ImageView from "@/views/ImageView.vue"
import AvatarView from "@/views/AvatarView.vue"
import ModelsView from "@/views/ModelsView.vue"
import TemplatesView from "@/views/TemplatesView.vue"
import EffectsView from "@/views/EffectsView.vue"
import UseCasesView from "@/views/UseCasesView.vue"
import ToolsView from "@/views/ToolsView.vue"
import AssetsView from "@/views/AssetsView.vue"
import AppDownloadView from "@/views/AppDownloadView.vue"
import ApiDocsView from "@/views/ApiDocsView.vue"

export const routes = [
  { path: "/", name: "home", component: HomeView, meta: { purpose: "首页工作台：生成器、热门功能、工具入口。" } },
  { path: "/login", redirect: "/create" },
  { path: "/pricing", redirect: "/create" },
  { path: "/create", name: "create", component: CreateView, meta: { purpose: "生成历史与底部生成器。" } },
  { path: "/video", name: "video", component: VideoView, meta: { purpose: "视频生成器与热门视频工具。" } },
  { path: "/image", name: "image", component: ImageView, meta: { purpose: "图像生成器与图像工具。" } },
  { path: "/avatar", name: "avatar", component: AvatarView, meta: { purpose: "数字人口播生成与人物库。" } },
  { path: "/agent", name: "agent", component: ModelsView, meta: { purpose: "智能体入口、灵感模板与工作流。" } },
  { path: "/models", redirect: "/agent" },
  { path: "/marketing-studio", name: "marketing", component: TemplatesView, meta: { purpose: "营销工作室与广告模板矩阵。" } },
  { path: "/templates", redirect: "/marketing-studio" },
  { path: "/use-cases", name: "use-cases", component: UseCasesView, meta: { purpose: "场景视频分类模板。" } },
  { path: "/tool", name: "tools", component: ToolsView, meta: { purpose: "AI 工具中心。" } },
  { path: "/tools", redirect: "/tool" },
  { path: "/video-effects", name: "effects", component: EffectsView, meta: { purpose: "视频/图片特效模板库。" } },
  { path: "/effects", redirect: "/video-effects" },
  { path: "/assets", name: "assets", component: AssetsView, meta: { purpose: "资产库与空状态。" } },
  { path: "/download", name: "download", component: AppDownloadView, meta: { purpose: "客户端下载页。" } },
  { path: "/about", redirect: "/download" },
  { path: "/api-platform/explore", name: "api", component: ApiDocsView, meta: { purpose: "API 平台模型发现、密钥、日志和 Webhook。" } },
  { path: "/api-docs", redirect: "/api-platform/explore" },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
