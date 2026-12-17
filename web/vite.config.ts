import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

const api = { "/api": "http://127.0.0.1:8000" };

export default defineConfig({
  plugins: [react()],
  server: { proxy: api },
  preview: { proxy: api },
  test: { environment: "jsdom" },
});
