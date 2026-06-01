import type { Component } from "vue"
import type { ToolSummary } from "@/api/types"
import { cleanToolDisplayText } from "@/utils/toolDisplayText"

export type ToolModeFilter = "all" | "video" | "image" | "digitalHuman" | "audio"

export const DEFAULT_TOOL_COVER_URL = "/pollo-assets/tool-ai-video.jpg"

export interface PolloToolCardModel {
  id: string
  title: string
  description: string
  image: string
  tag: string
  to: string
  useTo: string
  costLabel: string
  outputModality?: string | null
  inputModality?: string | null
  icon?: Component
}

function normalize(value?: string | null): string {
  return (value || "").trim().toLowerCase()
}

function includesAny(value: string, keywords: string[]): boolean {
  return keywords.some((keyword) => value.includes(keyword))
}

function isAgentTool(tool: Partial<ToolSummary>): boolean {
  const text = searchableText(tool)
  return includesAny(text, ["agent", "智能体", "工作流", "workflow"])
}

function isDigitalHumanTool(tool: Partial<ToolSummary>): boolean {
  const text = searchableText(tool)
  return includesAny(text, ["digital human", "digital_human", "avatar", "presenter", "数字人", "口播", "主播"])
}

function isAudioTool(tool: Partial<ToolSummary>): boolean {
  const text = searchableText(tool)
  return includesAny(text, ["audio", "voice", "speech", "tts", "music", "音频", "语音", "声音", "配音", "音乐"])
}

function toolEntryPath(toolCode: string): string {
  const encoded = encodeURIComponent(toolCode)
  if (toolCode === "banana_ppt_generator") {
    return "/tools/banana_ppt_generator/workspace"
  }
  return `/create?tool=${encoded}`
}

function searchableText(tool: Partial<ToolSummary>): string {
  return [
    tool.inputModality,
    tool.outputModality,
    tool.categoryName,
    tool.toolType,
    tool.toolName,
    tool.description,
    tool.modelName,
    tool.modelConfigName,
  ]
    .map((value) => normalize(value))
    .filter(Boolean)
    .join(" ")
}

export function isOnlineTool(tool: Pick<ToolSummary, "status">): boolean {
  return normalize(tool.status) === "online"
}

export function isVideoTool(tool: Partial<ToolSummary>): boolean {
  const text = searchableText(tool)
  return includesAny(text, ["video", "movie", "clip", "视频", "影片", "短片", "动效", "动画"])
}

export function isImageTool(tool: Partial<ToolSummary>): boolean {
  const text = searchableText(tool)
  return includesAny(text, ["image", "img", "picture", "photo", "图片", "图像", "照片", "海报", "封面"])
}

export function normalizePublicMediaUrl(value?: string | null, fallback = DEFAULT_TOOL_COVER_URL): string {
  const raw = value?.trim()
  if (!raw) return fallback
  if (/^(https?:)?\/\//i.test(raw) || raw.startsWith("data:")) return raw
  return raw.startsWith("/") ? raw : `/${raw}`
}

function fallbackCoverUrl(tool: Partial<ToolSummary>): string {
  if (isAgentTool(tool)) return "/pollo-assets/tool-agent.png"
  if (isImageTool(tool)) return "/pollo-assets/feature-gpt-image.jpg"
  return DEFAULT_TOOL_COVER_URL
}

export function toPolloToolCard(tool: ToolSummary): PolloToolCardModel {
  const title = cleanToolDisplayText(tool.toolName) || tool.toolCode
  const description =
    cleanToolDisplayText(tool.description) ||
    cleanToolDisplayText(tool.configNote) ||
    "点击进入工具并开始创作"
  const tag = cleanToolDisplayText(tool.categoryName) || tool.outputModality || "AI"

  return {
    id: tool.toolCode,
    title,
    description,
    image: normalizePublicMediaUrl(tool.coverUrl, fallbackCoverUrl(tool)),
    tag,
    to: `/tools/${encodeURIComponent(tool.toolCode)}`,
    useTo: toolEntryPath(tool.toolCode),
    costLabel: `${tool.estimatedCreditCost ?? 0} 算力`,
    outputModality: tool.outputModality,
    inputModality: tool.inputModality,
  }
}

export function toPolloToolCards(tools: ToolSummary[], mode: ToolModeFilter = "all"): PolloToolCardModel[] {
  return tools
    .filter(isOnlineTool)
    .filter((tool) => {
      if (mode === "video") return isVideoTool(tool)
      if (mode === "image") return isImageTool(tool)
      if (mode === "digitalHuman") return isDigitalHumanTool(tool)
      if (mode === "audio") return isAudioTool(tool)
      return true
    })
    .map(toPolloToolCard)
}
