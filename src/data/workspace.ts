import {
  Bot,
  Box,
  Clapperboard,
  Code2,
  Home,
  ImageIcon,
  LayoutGrid,
  Mic,
  MonitorSmartphone,
  Scissors,
  Sparkles,
  Ticket,
  UserRound,
  Video,
  Wand2,
  WalletCards,
  Zap,
} from "lucide-vue-next"
import type { MediaItem, NavItem, ToolItem } from "@/types"

export const media = {
  video: "/pollo-assets/tool-ai-video.jpg",
  image: "/pollo-assets/feature-gpt-image.jpg",
  transform: "/pollo-assets/feature-ai-transform.png",
  effects: "/pollo-assets/feature-video-effects.png",
  marketing: "/pollo-assets/feature-marketing.jpg",
  avatar: "/pollo-assets/tool-avatar.jpg",
  lip: "/pollo-assets/tool-lip-sync.jpg",
  editor: "/pollo-assets/tool-image-editor.jpg",
  style: "/pollo-assets/tool-style.jpg",
  agent: "/pollo-assets/tool-agent.png",
  voice: "/pollo-assets/tool-voice.jpg",
  product: "/pollo-assets/tool-marketing.jpg",
}

export const navGroups: { label?: string; items: NavItem[] }[] = [
  {
    items: [
      { label: "首页", icon: Home, to: "/", match: ["/"] },
      { label: "生成", icon: Sparkles, to: "/create" },
    ],
  },
  {
    label: "创意",
    items: [
      { label: "视频", icon: Video, to: "/video" },
      { label: "图片", icon: ImageIcon, to: "/image" },
      { label: "数字人", icon: UserRound, to: "/avatar" },
      { label: "智能体", icon: Bot, to: "/agent", match: ["/agent", "/models"] },
    ],
  },
  {
    label: "工作室",
    items: [{ label: "营销工作室", icon: WalletCards, to: "/marketing-studio" }],
  },
  {
    items: [
      { label: "场景视频", icon: LayoutGrid, to: "/use-cases" },
      { label: "工具", icon: Box, to: "/tool", match: ["/tool", "/tools"] },
      { label: "特效", icon: Wand2, to: "/video-effects", match: ["/video-effects", "/effects"] },
      { label: "资产", icon: Ticket, to: "/assets" },
    ],
  },
]

export const bottomNav: NavItem[] = [
  { label: "应用端", icon: MonitorSmartphone, to: "/download", match: ["/download", "/about"] },
  { label: "API", icon: Code2, to: "/api-platform/explore", match: ["/api-platform/explore", "/api-docs"] },
]

export const tools: ToolItem[] = [
  { title: "视频升级器", description: "提升分辨率、细节和清晰度。", image: media.style, tag: "画质", icon: Video, to: "/tool" },
  { title: "视频增强器", description: "修复低光、噪点和模糊画面。", image: media.video, tag: "增强", icon: Sparkles, to: "/tool" },
  { title: "嘴型同步", description: "让口播音频与人物口型自然匹配。", image: media.lip, tag: "口播", icon: Mic, to: "/avatar" },
  { title: "视频换脸器", description: "用于角色替换和创意短片。", image: media.avatar, tag: "人像", icon: UserRound, to: "/avatar" },
  { title: "视频背景移除器", description: "自动抠像并替换场景背景。", image: media.editor, tag: "抠像", icon: Scissors, to: "/tool" },
  { title: "AI 视频延长器", description: "延展镜头时长和叙事空间。", image: media.transform, tag: "最新", icon: Zap, to: "/video" },
  { title: "AI视频编辑器", description: "裁剪、重绘、补帧和风格转换。", image: media.effects, tag: "编辑", icon: Wand2, to: "/video" },
  { title: "图像生成视频", description: "上传图片并生成镜头运动。", image: media.image, tag: "图生视频", icon: Clapperboard, to: "/video" },
  { title: "AI 图像生成器", description: "生成海报、角色和商品图。", image: media.image, tag: "图片", icon: ImageIcon, to: "/image" },
  { title: "智能体工作流", description: "串联脚本、素材、模型和导出。", image: media.agent, tag: "智能体", icon: Bot, to: "/agent" },
  { title: "视频字幕移除器", description: "清理成片字幕、贴纸和遮挡文字。", image: media.effects, tag: "编辑", icon: Scissors, to: "/tool" },
  { title: "AI音效生成器", description: "为镜头生成环境音、转场声和品牌音效。", image: media.voice, tag: "音频", icon: Mic, to: "/tool" },
]

export const templates: MediaItem[] = [
  { title: "新品上市短片", subtitle: "电商", image: media.marketing, to: "/marketing-studio", tag: "营销" },
  { title: "节日营销视频", subtitle: "热门", image: media.effects, to: "/use-cases", tag: "模板" },
  { title: "品牌故事开场", subtitle: "品牌", image: media.video, to: "/use-cases", tag: "视频" },
  { title: "数字人口播封面", subtitle: "口播", image: media.voice, to: "/avatar", tag: "数字人" },
  { title: "产品图转短片", subtitle: "商品", image: media.product, to: "/video", tag: "图生视频" },
  { title: "复刻爆款视频", subtitle: "社媒", image: media.agent, to: "/agent", tag: "智能体" },
]

export const modelCards = [
  { name: "Pollo 2.0", type: "视频", speed: "快速", quality: "经济", image: media.video },
  { name: "Kling 3.0", type: "视频", speed: "标准", quality: "强运动", image: media.effects },
  { name: "GPT Image 2", type: "图片", speed: "快速", quality: "商业图", image: media.image },
  { name: "Avatar Live", type: "数字人", speed: "标准", quality: "自然口播", image: media.avatar },
  { name: "Workflow Agent", type: "智能体", speed: "自动", quality: "多步骤", image: media.agent },
]

export const effectCategories = ["商业广告", "Pollo Transitions", "Visual Effects", "运镜", "模仿", "病毒性的", "宠物展", "角色切换", "节日", "艺术", "动作", "互动"]

export const effects: MediaItem[] = [
  { title: "虚拟试穿", subtitle: "3.8K", image: media.product, to: "/video-effects", tag: "商业广告" },
  { title: "追逐产品", subtitle: "5.2K", image: media.marketing, to: "/video-effects", tag: "热门" },
  { title: "AI 360 旋转视频", subtitle: "6.1K", image: media.effects, to: "/video-effects", tag: "运镜" },
  { title: "火焰转场", subtitle: "1K", image: media.transform, to: "/video-effects", tag: "转场" },
  { title: "动作人偶", subtitle: "4.9K", image: media.avatar, to: "/video-effects", tag: "Visual" },
  { title: "丝滑变形转场", subtitle: "315", image: media.video, to: "/video-effects", tag: "Transitions" },
]

export const apiModels = [
  { name: "pollo-2.0", provider: "Pollo-ai", type: ["文生视频", "图生视频"], description: "快速、经济的视频生成模型，支持音频控制和灵活时长。", image: media.video },
  { name: "seedance-2.0", provider: "Pollo-ai", type: ["文生视频", "图生视频"], description: "适合多镜头叙事和稳定角色的下一代视频模型。", image: media.effects },
  { name: "kling-3.0", provider: "Pollo-ai", type: ["文生视频", "图生视频"], description: "复杂运动建模和专业级物理模拟。", image: media.transform },
  { name: "veo-3.1", provider: "Pollo-ai", type: ["文生视频", "图生视频"], description: "更丰富的原生音频和参考图像控制。", image: media.marketing },
  { name: "gpt-image-2", provider: "Pollo-ai", type: ["文生图像", "图生图像"], description: "商业图、海报和产品视觉生成。", image: media.image },
  { name: "avatar-live", provider: "Pollo-ai", type: ["数字人"], description: "照片驱动口播和多语言音色。", image: media.avatar },
]
