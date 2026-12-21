import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import { loadEnv } from 'vite';
import { configDefaults, defineConfig } from 'vitest/config';
import { contentSecurityPolicy } from './build/csp.ts';
import { seo } from './build/seo.ts';

export default defineConfig(({ mode }) => ({
  // VITE_SITE_URL: the site's public address, which link previews need in full
  plugins: [
    react(),
    tailwindcss(),
    seo(env(mode).VITE_SITE_URL),
    // VITE_API_URL: the one address the page may call, besides itself
    contentSecurityPolicy(env(mode).VITE_API_URL),
  ],
  // Fixed ports away from Vite's defaults, so the site runs next to other local projects
  server: {
    port: 5180,
    strictPort: true,
    // Vite serves only this folder by default; the design-token test reads docs/DESIGN.md
    fs: { allow: ['.', '../docs'] },
  },
  // Two pages: the chat-first one at / and the portfolio at /portfolio/ (ADR-041)
  build: { rolldownOptions: { input: ['index.html', 'portfolio/index.html'] } },
  preview: { port: 4180, strictPort: true },
  test: {
    environment: 'jsdom',
    // Playwright runs e2e/ in a real browser (npm run e2e)
    exclude: [...configDefaults.exclude, 'e2e/**'],
    setupFiles: ['./src/test/setup.ts'],
    // Vitest replaces CSS with empty modules; the token test needs the real file
    css: { include: [/tokens\.css/] },
  },
}));

function env(mode: string) {
  return loadEnv(mode, process.cwd(), 'VITE_');
}
