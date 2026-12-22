import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  base: "./",
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://127.0.0.1:8003",
      "/ws": { target: "ws://127.0.0.1:8003", ws: true },
      "/mocksites": "http://127.0.0.1:8003",
    },
  },
});
