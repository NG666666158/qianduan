import { fileURLToPath, URL } from "node:url"
import { defineConfig } from "vite"
import vue from "@vitejs/plugin-vue"
import tailwindcss from "@tailwindcss/vite"

function stripBrowserOrigin(proxyReq: import("node:http").ClientRequest) {
  proxyReq.removeHeader("origin")
}

export default defineConfig({
  plugins: [vue(), tailwindcss()],
  publicDir: "asset",
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./src", import.meta.url)),
    },
  },
  server: { allowedHosts: ["wlcloudai.com", "www.wlcloudai.com", "8.134.93.203"],
    port: 5173,
    proxy: {
      "/api": {
        target: process.env.VITE_DEV_PROXY_TARGET ?? "http://127.0.0.1:8080",
        changeOrigin: true,
        configure(proxy) {
          proxy.on("proxyReq", stripBrowserOrigin)
        },
      },
      "/generated": {
        target: process.env.VITE_DEV_PROXY_TARGET ?? "http://127.0.0.1:8080",
        changeOrigin: true,
        configure(proxy) {
          proxy.on("proxyReq", stripBrowserOrigin)
        },
      },
    },
  },
})
