import { defineConfig } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';

export default defineConfig({
  plugins: [svelte()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    watch: { usePolling: true }, // nécessaire pour le hot reload sous Docker/WSL
    proxy: {
      '/api': process.env.BACKEND_URL || 'http://localhost:8000',
    },
  },
});
