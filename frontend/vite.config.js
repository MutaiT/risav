import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'


const django = 'http://127.0.0.1:8000'

export default defineConfig({
  plugins: [react()],
  server: {


    port: 5173,
    strictPort: true,
    proxy: {

      '^/$': django,
      '/api': django,
      '/admin': django,
      '/login': django,
      '/logout': django,
      '/signup': django,
      '/static': django,
    },
  },
})
