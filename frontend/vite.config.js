import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
   server: {
  proxy: {
    // Envía las peticiones de la API al backend Django.
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
    },

    // Envía las peticiones de facturas al backend Django.
    '/facturas': {
      target: 'http://localhost:8000',
      changeOrigin: true,
    },
  },
},
})