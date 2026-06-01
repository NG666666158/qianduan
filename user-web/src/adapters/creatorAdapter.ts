import type { ToolDetail, ToolField, ToolSummary } from "@/api/types"

export type CreatorMode = "video" | "image" | "agent" | "digitalHuman" | "audio"

export interface PolloComposerState {
  mode: CreatorMode
  prompt: string
  generationType?: string
  modelLabel?: string
  toolCode?: string
  ratio?: string
  durationSeconds?: number
  quality?: string
  outputCount?: number
  uploadedAssetUrl?: string | null
}

export interface ComposerModelOption {
  key: string
  label: string
  toolCode?: string
  modelConfigId?: number | null
  modelName?: string | null
  estimatedCreditCost?: number
  auto?: boolean
}

export interface ComposerFormatValueOption<T extends string | number = string | number> {
  label: string
  value: T
}

export interface ComposerFormatOptions {
  duration: ComposerFormatValueOption<number>[]
  quality: ComposerFormatValueOption<string>[]
  ratio: ComposerFormatValueOption<string>[]
  count: ComposerFormatValueOption<number>[]
  labels: {
    duration: string
    quality: string
    ratio: string
    count: string
  }
  defaults: {
    duration?: number
    quality?: string
    ratio?: string
    count?: number
  }
}

export interface ResolvedCreatorTask {
  toolCode: string
  params: Record<string, unknown>
  missingRequiredFields: string[]
  handledFieldKeys: string[]
}

function normalize(value?: string | null): string {
  return (value || "").trim().toLowerCase()
}

function normalizeFieldText(value?: string | null): string {
  return (value || "").replace(/([a-z0-9])([A-Z])/g, "$1 $2").trim().toLowerCase()
}

function searchableToolText(tool: Partial<ToolSummary>): string {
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

function modalityText(value?: string | null): string {
  return normalize(value).replace(/[^a-z0-9]+/g, " ")
}

function includesAny(value: string, keywords: string[]): boolean {
  return keywords.some((keyword) => value.includes(keyword))
}

function isOnlineTool(tool: Pick<ToolSummary, "status">): boolean {
  return normalize(tool.status) === "online"
}

function isVideoTool(tool: Partial<ToolSummary>): boolean {
  const output = modalityText(tool.outputModality)
  const handler = normalize(tool.executionHandler)
  if (output.includes("video") || handler.includes("video_generation")) return true
  if (output && !output.includes("video")) return false
  return includesAny(searchableToolText(tool), ["video", "movie", "clip", "视频", "影片", "短片", "动效", "动画"])
}

function isImageTool(tool: Partial<ToolSummary>): boolean {
  const output = modalityText(tool.outputModality)
  const handler = normalize(tool.executionHandler)
  if (output.includes("image") || handler.includes("image_generation")) return true
  if (output && !output.includes("image")) return false
  return includesAny(searchableToolText(tool), ["image", "img", "picture", "photo", "图片", "图像", "照片", "海报", "封面"])
}

function isAgentTool(tool: Partial<ToolSummary>): boolean {
  const text = searchableToolText(tool)
  return normalize(tool.toolType).includes("agent") || includesAny(text, ["agent", "智能体"])
}

function isDigitalHumanTool(tool: Partial<ToolSummary>): boolean {
  return includesAny(searchableToolText(tool), ["digital human", "digital_human", "avatar", "presenter", "数字人", "口播", "主播"])
}

function isAudioTool(tool: Partial<ToolSummary>): boolean {
  return includesAny(searchableToolText(tool), ["audio", "voice", "speech", "tts", "music", "音频", "语音", "声音", "配音", "音乐"])
}

function classifyCreatorToolMode(tool: Partial<ToolSummary>): CreatorMode {
  if (isDigitalHumanTool(tool)) return "digitalHuman"
  if (isAudioTool(tool)) return "audio"
  if (isImageTool(tool)) return "image"
  if (!isVideoTool(tool) && isAgentTool(tool)) return "agent"
  return "video"
}

function toolMatchesMode(tool: Partial<ToolSummary>, mode: CreatorMode): boolean {
  if (mode === "agent") return isAgentTool(tool)
  return classifyCreatorToolMode(tool) === mode
}

function fieldText(field: ToolField): string {
  return normalizeFieldText(`${field.fieldKey} ${field.fieldName} ${field.placeholder || ""}`)
}

function hasFieldValue(value: unknown): boolean {
  if (value === undefined || value === null) return false
  if (typeof value === "string") return value.trim().length > 0
  return true
}

function findField(fields: ToolField[], keywords: string[]): ToolField | undefined {
  return fields.find((field) => {
    const text = fieldText(field)
    return keywords.some((keyword) => matchesFieldKeyword(text, keyword))
  })
}

function matchesFieldKeyword(text: string, keyword: string): boolean {
  const key = normalizeFieldText(keyword)
  if (!key) return false
  if (/^[a-z0-9_]+$/.test(key)) {
    const tokens = new Set(text.split(/[^a-z0-9]+|_/).filter(Boolean))
    const keyTokens = key.split(/[^a-z0-9]+|_/).filter(Boolean)
    if (keyTokens.length > 1) return keyTokens.every((token) => tokens.has(token))
    return tokens.has(key)
  }
  return text.includes(key)
}

function setIfField(
  params: Record<string, unknown>,
  handled: Set<string>,
  field: ToolField | undefined,
  value: unknown,
  markHandledWhenMapped = false,
) {
  if (!field) return
  if (markHandledWhenMapped) handled.add(field.fieldKey)
  if (!hasFieldValue(value)) return
  params[field.fieldKey] = value
  handled.add(field.fieldKey)
}

function compactLabel(value?: string | null): string {
  return (value || "").replace(/\s+/g, " ").trim()
}

function isRealModelBoundTool(tool: Partial<ToolSummary>): boolean {
  if (!tool.modelConfigId && !compactLabel(tool.modelConfigName) && !compactLabel(tool.modelName)) return false
  const text = searchableToolText(tool)
  return !includesAny(`${text} ${normalize(tool.toolCode)}`, ["local-media-mock", "local mock", "local_mock"])
}

function optionLabel(option: NonNullable<ToolField["options"]>[number]): string {
  if (typeof option === "string") return option
  return option.label || option.value
}

function optionValue(option: NonNullable<ToolField["options"]>[number]): string {
  if (typeof option === "string") return option
  return option.value || option.label
}

function optionsFromJson(raw?: string | null): NonNullable<ToolField["options"]> {
  if (!raw || !raw.trim()) return []
  try {
    const parsed = JSON.parse(raw)
    if (!Array.isArray(parsed)) return []
    return parsed
      .map((item) => {
        if (typeof item === "string" || typeof item === "number") return String(item)
        if (item && typeof item === "object") {
          const label = compactLabel(String(item.label ?? item.name ?? item.value ?? ""))
          const value = compactLabel(String(item.value ?? item.label ?? item.name ?? ""))
          if (label || value) return { label: label || value, value: value || label }
        }
        return null
      })
      .filter((item): item is NonNullable<ToolField["options"]>[number] => Boolean(item))
  } catch {
    return []
  }
}

function fieldOptions(field: ToolField | undefined): NonNullable<ToolField["options"]> {
  if (!field) return []
  if (field.options?.length) return field.options
  return optionsFromJson(field.optionsJson)
}

function numberFromOption(value: unknown): number | null {
  if (typeof value === "number" && Number.isFinite(value)) return value
  const match = String(value ?? "").match(/\d+(?:\.\d+)?/)
  if (!match) return null
  const numeric = Number(match[0])
  return Number.isFinite(numeric) ? numeric : null
}

function normalizeComparable(value: unknown): string {
  return String(value ?? "").trim().toLowerCase()
}

function defaultString(field: ToolField | undefined, options: ComposerFormatValueOption<string>[]): string | undefined {
  if (!field || options.length === 0) return options[0]?.value
  const raw = normalizeComparable(field.defaultValue)
  if (raw) {
    const matched = options.find((option) =>
      normalizeComparable(option.value) === raw || normalizeComparable(option.label) === raw,
    )
    return matched?.value ?? String(field.defaultValue)
  }
  return options[0]?.value
}

function defaultNumber(field: ToolField | undefined, options: ComposerFormatValueOption<number>[]): number | undefined {
  if (!field || options.length === 0) return options[0]?.value
  const defaultValue = field.defaultValue
  if (defaultValue !== undefined && defaultValue !== null && String(defaultValue).trim()) {
    const raw = normalizeComparable(defaultValue)
    const matched = options.find((option) =>
      normalizeComparable(option.value) === raw || normalizeComparable(option.label) === raw,
    )
    return matched?.value ?? numberFromOption(defaultValue) ?? options[0]?.value
  }
  return options[0]?.value
}

export function selectDefaultTool(tools: ToolSummary[], mode: CreatorMode): ToolSummary | null {
  const candidates = tools.filter(isOnlineTool)
  const matched = candidates.find((tool) => toolMatchesMode(tool, mode) && isRealModelBoundTool(tool))
    ?? candidates.find((tool) => toolMatchesMode(tool, mode))
  return matched ?? null
}

export function creatorModeForTool(tool: Partial<ToolSummary> | null | undefined): CreatorMode {
  return tool ? classifyCreatorToolMode(tool) : "video"
}

export function buildComposerModelOptions(tools: ToolSummary[], mode: CreatorMode): ComposerModelOption[] {
  const candidates = tools.filter((tool) => isOnlineTool(tool) && toolMatchesMode(tool, mode) && isRealModelBoundTool(tool))
  const automatic: ComposerModelOption = {
    key: "auto",
    label: "自动选择",
    toolCode: candidates[0]?.toolCode,
    auto: true,
  }
  const configured = candidates.map((tool) => {
    const label =
      compactLabel(tool.modelConfigName) ||
      compactLabel(tool.modelName) ||
      compactLabel(tool.toolName) ||
      tool.toolCode
    return {
      key: `tool:${tool.toolCode}`,
      label,
      toolCode: tool.toolCode,
      modelConfigId: tool.modelConfigId,
      modelName: tool.modelName,
      estimatedCreditCost: tool.estimatedCreditCost,
    }
  })
  return [automatic, ...configured]
}

export function buildComposerFormatOptions(fields: ToolField[] = []): ComposerFormatOptions {
  const durationField = findField(fields, ["duration", "time", "seconds", "时长", "秒", "长度"])
  const qualityField = findField(fields, ["quality", "resolution", "mode", "tier", "清晰", "分辨率", "画质", "质量", "档位", "模式"])
  const ratioField = findField(fields, ["ratio", "aspect", "比例", "画幅", "尺寸"])
  const countField = findField(fields, ["count", "num", "quantity", "output count", "image count", "num images", "batch size", "数量", "张数"])

  const duration = fieldOptions(durationField)
    .map((option) => {
      const numeric = numberFromOption(optionValue(option) || optionLabel(option))
      return numeric === null ? null : { label: optionLabel(option), value: numeric }
    })
    .filter((option): option is ComposerFormatValueOption<number> => Boolean(option))

  const quality = fieldOptions(qualityField).map((option) => ({
    label: optionLabel(option),
    value: optionValue(option),
  }))

  const ratio = fieldOptions(ratioField).map((option) => ({
    label: optionLabel(option),
    value: optionValue(option),
  }))

  const count = fieldOptions(countField)
    .map((option) => {
      const numeric = numberFromOption(optionValue(option) || optionLabel(option))
      return numeric === null ? null : { label: optionLabel(option), value: numeric }
    })
    .filter((option): option is ComposerFormatValueOption<number> => Boolean(option))
  if (count.length === 0 && countField && (countField.fieldType === "number" || countField.fieldType === "slider")) {
    count.push(...[1, 2, 3, 4].map((value) => ({ label: String(value), value })))
  }

  return {
    duration,
    quality,
    ratio,
    count,
    labels: {
      duration: durationField?.fieldName || "视频长度",
      quality: qualityField?.fieldName || "分辨率",
      ratio: ratioField?.fieldName || "长宽比",
      count: countField?.fieldName || "输出数量",
    },
    defaults: {
      duration: defaultNumber(durationField, duration),
      quality: defaultString(qualityField, quality),
      ratio: defaultString(ratioField, ratio),
      count: defaultNumber(countField, count),
    },
  }
}

export function resolveCreatorTask(
  state: PolloComposerState,
  tool: ToolDetail,
  advancedParams: Record<string, unknown> = {},
): ResolvedCreatorTask {
  const params: Record<string, unknown> = { ...advancedParams }
  const handled = new Set<string>(
    Object.entries(advancedParams)
      .filter(([, value]) => hasFieldValue(value))
      .map(([key]) => key),
  )
  const fields = [...(tool.fields || [])].sort((a, b) => a.sortOrder - b.sortOrder)

  setIfField(params, handled, findField(fields, ["prompt", "提示词", "描述", "内容", "text"]), state.prompt, true)
  setIfField(params, handled, findField(fields, ["ratio", "aspect", "比例", "画幅", "尺寸"]), state.ratio, true)
  setIfField(params, handled, findField(fields, ["duration", "时长", "秒"]), state.durationSeconds, state.mode !== "image")
  setIfField(params, handled, findField(fields, ["quality", "resolution", "mode", "tier", "清晰", "分辨率", "画质", "质量", "档位", "模式"]), state.quality, state.mode !== "image")
  setIfField(
    params,
    handled,
    findField(fields, ["count", "num", "quantity", "output count", "image count", "num images", "batch size", "数量", "张数"]),
    state.outputCount,
    state.mode === "image",
  )
  setIfField(params, handled, findField(fields, ["image", "file", "asset", "参考", "上传"]), state.uploadedAssetUrl)

  const missingRequiredFields = fields
    .filter((field) => field.required)
    .filter((field) => !hasFieldValue(params[field.fieldKey]))
    .map((field) => field.fieldKey)

  return {
    toolCode: tool.toolCode,
    params,
    missingRequiredFields,
    handledFieldKeys: [...handled],
  }
}

export function getAdvancedFields(tool: ToolDetail | null, handledFieldKeys: string[]): ToolField[] {
  if (!tool) return []
  const handled = new Set(handledFieldKeys)
  return (tool.fields || []).filter((field) => !handled.has(field.fieldKey))
}
