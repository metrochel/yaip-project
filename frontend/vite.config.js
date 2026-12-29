import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import fs from 'fs'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    https: {
      key: fs.readFileSync("../cert/localhost+2-key.pem"),
      cert: fs.readFileSync("../cert/localhost+2.pem")
    },
    proxy: {
      "/api": {
        "target": "https://127.0.0.1:5000",
        "changeOrigin": true,
        secure: false
      },
      "/assets": {
        "target": "https://127.0.0.1:5000",
        "changeOrigin": true,
        secure: false
      }
    }
  }
})
