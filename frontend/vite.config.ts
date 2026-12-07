import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// App gọi /api/... ; Vite chuyển tiếp sang API Python (server giả hoặc API thật), cả khi `npm run dev` lẫn
// `npm run preview` (bản build cho buổi thử).
// Đổi địa chỉ API: API_TARGET=http://127.0.0.1:8001 npm run dev
const target = process.env.API_TARGET ?? 'http://127.0.0.1:8000'
const proxy = { '/api': { target, changeOrigin: true } }
// Buổi thử mở app ra Internet qua `cloudflared tunnel` (HANDOVER Mức 4): cho phép tên miền *.trycloudflare.com.
const allowedHosts = ['.trycloudflare.com']

export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy, allowedHosts },
  preview: { port: 4173, proxy, allowedHosts },
})
