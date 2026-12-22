import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  base: "./",
  server: {
    port: 5173,
    proxy: {
      "/api": "http://localhost:8000",
      "/research": "http://localhost:8000",
      "/verify": "http://localhost:8000",
      "/script-writer": "http://localhost:8000",
      "/translate": "http://localhost:8000",
      "/video": "http://localhost:8000",
      "/audio": "http://localhost:8000",
      "/quality": "http://localhost:8000",
      "/approval": "http://localhost:8000",
      "/publish": "http://localhost:8000",
      "/analytics": "http://localhost:8000",
      "/health": "http://localhost:8000",
    },
  },
});