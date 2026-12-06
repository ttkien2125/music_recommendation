import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// App gọi /api/... ; Vite chuyển tiếp sang API Python (server giả hoặc API thật).
// Đổi địa chỉ API: API_TARGET=http://127.0.0.1:8001 npm run dev
const target = process.env.API_TARGET ?? 'http://127.0.0.1:8000'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: { '/api': { target, changeOrigin: true } },
  },
})
