import { fileURLToPath } from "node:url";

import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

/**
 * Build estático offline servido pelo backend com `dashboard --static-dir frontend/dist` (CP-2):
 * - base `/` e artefatos em `dist/assets/` (única pasta pública além de `index.html`);
 * - nada embutido como `data:` (assetsInlineLimit 0) e sem polyfill de modulepreload;
 * - sem mapas de código-fonte (extensão `.map` não é servida);
 * - servidor de desenvolvimento só em loopback e SEM proxy: nenhum cabeçalho de segurança é removido ou
 *   reescrito (A02). A validação same-origin usa o próprio DashboardServer.
 */
export default defineConfig({
  base: "/",
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
  },
  build: {
    outDir: "dist",
    assetsDir: "assets",
    emptyOutDir: true,
    assetsInlineLimit: 0,
    sourcemap: false,
    modulePreload: { polyfill: false },
  },
  server: { host: "127.0.0.1", port: 5173, strictPort: true },
  preview: { host: "127.0.0.1", port: 4173, strictPort: true },
});
