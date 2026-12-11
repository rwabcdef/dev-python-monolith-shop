import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// `npm run dev` serves on http://localhost:27405 and forwards /api to the
// operational stack on 27402 (start it with docker compose first).
export default defineConfig({
  plugins: [react()],
  build: { chunkSizeWarningLimit: 1000 },
  server: {
    port: 27405,
    strictPort: true,
    proxy: {
      '/api': 'http://localhost:27402',
    },
  },
});
