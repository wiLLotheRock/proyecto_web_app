import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { VitePWA } from "vite-plugin-pwa";

export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: "autoUpdate",
      devOptions: { enabled: true }, // permite instalar la PWA tambien en `npm run dev`
      includeAssets: ["icons/*.svg"],
      manifest: {
        name: "StudyLock UNJBG",
        short_name: "StudyLock",
        description: "Microaprendizaje e interrupcion positiva para estudiantes UNJBG",
        theme_color: "#1e3a8a",
        background_color: "#0f172a",
        display: "standalone",
        orientation: "portrait",
        start_url: "/",
        lang: "es",
        icons: [
          { src: "icons/icon.svg", sizes: "any", type: "image/svg+xml", purpose: "any" },
          { src: "icons/icon.svg", sizes: "any", type: "image/svg+xml", purpose: "maskable" },
        ],
      },
      workbox: {
        // La app necesita red para el backend; cache solo del shell.
        navigateFallbackDenylist: [/^\/api\//],
        runtimeCaching: [],
      },
    }),
  ],
  server: {
    host: true, // expone en la red local para probar desde el celular via QR
    port: 5173,
  },
});
