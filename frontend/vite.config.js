import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',   // Exposes the server to the Docker network so your Mac can see it
    port: 3000,        // Forces Vite to use port 3000 instead of its default 5173
    strictPort: true,  // Tells Vite to crash if 3000 is taken, instead of silently switching to 3001
    watch: {
      usePolling: true // Ensures hot-reloading works perfectly between Mac and Docker
    }
  }
})