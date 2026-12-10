import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    proxy: {
      "/api/session": "http://localhost:5000",
      "/api": "http://localhost:5000",
      "/database": "http://localhost:5000",
      "/pngs": "http://localhost:5000",
      "/stls": "http://localhost:5000",
    },
    allowedHosts: ["puchatek.lan"],
  },
});
