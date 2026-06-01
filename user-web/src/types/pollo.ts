import type { Component } from "vue"

export type PolloNavItem = {
  label: string
  icon: Component
  to: string
  match?: string[]
}

export type PolloMediaItem = {
  title: string
  subtitle?: string
  image: string
  to?: string
  tag?: string
}

export type PolloStaticToolItem = {
  title: string
  description: string
  image: string
  tag: string
  icon: Component
  to?: string
}
