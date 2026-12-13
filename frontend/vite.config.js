import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    // En desarrollo, /api va al Gateway de los microservicios (ms-gateway-server :8080)
    proxy: { '/api': 'http://localhost:8080' },
  },
})
