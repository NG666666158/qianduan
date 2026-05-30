import type { Component } from "vue"

export type NavItem = {
  label: string
  icon: Component
  to: string
  match?: string[]
}

export type MediaItem = {
  title: string
  subtitle?: string
  image: string
  to?: string
  tag?: string
}

export type ToolItem = {
  title: string
  description: string
  image: string
  tag: string
  icon: Component
  to?: string
}

export type StatItem = {
  label: string
  value: string
  tone?: string
}
