import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Django runs on :8000. Vite sends these paths there, so React and Django
// look like one site to the browser: same cookies, no CORS setup needed.
const django = 'http://127.0.0.1:8000'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': django,
      '/admin': django,
      '/login': django,
      '/logout': django,
      '/signup': django,
      '/static': django,
    },
  },
})
