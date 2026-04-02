import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  base: '/ui/',
  build: {
    outDir: 'dist',
    emptyOutDir: true,
    sourcemap: false,
  },
  server: {
    proxy: {
      '/reset': 'http://localhost:7860',
      '/step': 'http://localhost:7860',
      '/state': 'http://localhost:7860',
      '/tasks': 'http://localhost:7860',
      '/baseline': 'http://localhost:7860',
      '/grader': 'http://localhost:7860',
      '/ai': 'http://localhost:7860',
    }
  }
})
