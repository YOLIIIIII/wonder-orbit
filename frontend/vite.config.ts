import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
declare const process: { env: Record<string, string | undefined> };
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: { "/api": process.env.WONDER_API_TARGET || "http://127.0.0.1:8000" },
  },
  test: { environment: "jsdom", setupFiles: ["./src/test-setup.ts"] },
});
