import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
  server: {
    // 开发启动时预热常用入口文件，减少首次打开页面的编译等待
    warmup: {
      clientFiles: [
        './src/main.js',
        './src/App.vue',
        './src/router/index.js',
        './src/main/home.vue',
        './src/main/problem.vue',
      ],
    },
  },
  build: {
    // 将体积较大的第三方库拆成独立 chunk，避免首屏加载一个几 MB 的包
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (!id.includes('node_modules')) return
          if (id.includes('monaco-editor')) return 'monaco-editor'
          if (id.includes('ckeditor')) return 'ckeditor'
          if (id.includes('echarts') || id.includes('zrender')) return 'echarts'
          if (id.includes('highlight.js')) return 'highlight'
        },
      },
    },
  },
})
