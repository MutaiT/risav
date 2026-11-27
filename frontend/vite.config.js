import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Django runs on :8000. Vite sends these paths there, so React and Django
// look like one site to the browser: same cookies, no CORS setup needed.
const django = 'http://127.0.0.1:8000'

export default defineConfig({
  plugins: [react()],
  server: {
    // Always 5173: Django trusts this address for CSRF (CSRF_TRUSTED_ORIGINS).
    // If it's taken, stop with an error instead of quietly moving to 5174.
    port: 5173,
    strictPort: true,
    proxy: {
      // Exactly "/" is Django's landing page (a regex, so it doesn't catch every path)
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
