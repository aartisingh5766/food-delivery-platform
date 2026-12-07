import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

const API = process.env.VITE_API_PROXY || 'http://127.0.0.1:8000';
const here = fileURLToPath(new URL('.', import.meta.url));

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // Allow the real path too (handy when the project is opened through a mapped drive / symlink)
    fs: { allow: [here, fs.realpathSync.native(here)] },
    proxy: {
      '/api': { target: API, changeOrigin: true, ws: true },
      '/docs': API,
      '/openapi.json': API,
    },
  },
});
