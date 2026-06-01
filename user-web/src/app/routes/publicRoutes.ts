import type { RouteRecordRaw } from "vue-router"

import LoginPage from "@/pages/Login/Page.vue"
import PolloVideoPage from "@/pages/PolloVideo/Page.vue"
import PolloImagePage from "@/pages/PolloImage/Page.vue"
import PolloToolsPage from "@/pages/PolloTools/Page.vue"
import AgentPlaceholderPage from "@/pages/AgentPlaceholder/Page.vue"
import PublicProfilePage from "@/pages/PublicProfile/Page.vue"
import CommunityDiscoverPage from "@/pages/CommunityDiscover/Page.vue"

export const publicRoutes: RouteRecordRaw[] = [
  {
    path: "/",
    name: "RootLogin",
    meta: { requiresAuth: false },
    component: LoginPage,
  },
  {
    path: "/login",
    name: "Login",
    meta: { requiresAuth: false },
    component: LoginPage,
  },
  {
    path: "/video",
    name: "PolloVideo",
    meta: { requiresAuth: false },
    component: PolloVideoPage,
  },
  {
    path: "/image",
    name: "PolloImage",
    meta: { requiresAuth: false },
    component: PolloImagePage,
  },
  {
    path: "/tool",
    name: "ToolList",
    meta: { requiresAuth: false },
    component: PolloToolsPage,
  },
  {
    path: "/tools",
    redirect: (to) => ({ path: "/tool", query: to.query }),
  },
  {
    path: "/marketplace",
    redirect: (to) => ({ path: "/tool", query: to.query }),
  },
  {
    path: "/agents",
    name: "AgentPlaceholder",
    meta: { requiresAuth: false },
    component: AgentPlaceholderPage,
  },
  {
    path: "/chat/:toolId",
    name: "Chat",
    meta: { requiresAuth: false },
    component: () => import("@/pages/Chat/Page.vue"),
  },
  {
    path: "/tools/:id",
    name: "ToolDetail",
    meta: { requiresAuth: false },
    component: () => import("@/pages/ToolDetail/Page.vue"),
    props: true,
  },
  {
    path: "/community",
    name: "CommunityDiscover",
    meta: { requiresAuth: false },
    component: CommunityDiscoverPage,
  },
  {
    path: "/u/:userId",
    name: "PublicProfile",
    meta: { requiresAuth: false },
    component: PublicProfilePage,
  },
  {
    path: "/community/posts/:postId",
    name: "CommunityPost",
    meta: { requiresAuth: false },
    component: () => import("@/pages/CommunityPost/Page.vue"),
    props: true,
  },
]
