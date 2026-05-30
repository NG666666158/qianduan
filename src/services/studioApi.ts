export type GeneratePayload = {
  mode: "video" | "image" | "avatar" | "agent"
  prompt: string
  model?: string
  ratio?: string
  duration?: number
  outputCount?: number
  assetIds?: string[]
}

export type TaskResponse = {
  id: string
  status: "queued" | "running" | "succeeded" | "failed"
  previewUrl?: string
}

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "/api"

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers ?? {}),
    },
    ...options,
  })

  if (!response.ok) {
    throw new Error(`Studio API ${response.status}: ${await response.text()}`)
  }

  return response.json() as Promise<T>
}

export const studioApi = {
  createTask(payload: GeneratePayload) {
    return request<TaskResponse>("/tasks", {
      method: "POST",
      body: JSON.stringify(payload),
    })
  },
  getTask(id: string) {
    return request<TaskResponse>(`/tasks/${id}`)
  },
  listAssets() {
    return request<Array<{ id: string; title: string; type: string; url: string }>>("/assets")
  },
  listModels() {
    return request<Array<{ id: string; name: string; type: string }>>("/models")
  },
}
