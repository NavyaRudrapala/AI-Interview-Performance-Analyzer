import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  // Fixed port so it always matches the CORS setting in backend/main.py
  server: { port: 5173, strictPort: true },
});
