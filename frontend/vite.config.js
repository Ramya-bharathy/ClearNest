import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// In development, Vite forwards /api and /uploads to the FastAPI server,
// so the browser never has to deal with CORS.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": "http://127.0.0.1:8000",
      "/uploads": "http://127.0.0.1:8000",
    },
  },
});
