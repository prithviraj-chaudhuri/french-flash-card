import { fileURLToPath } from "node:url";

import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";

const rootDir = fileURLToPath(new URL("..", import.meta.url));

export default defineConfig(({ mode }) => {
  // Variables already in the environment take precedence over the root .env file.
  const env = loadEnv(mode, rootDir, "");
  const apiTarget = env.VITE_API_PROXY_TARGET || `http://localhost:${env.BACKEND_PORT || 8000}`;

  return {
    plugins: [react(), tailwindcss()],
    // `vite preview` inherits this proxy.
    server: { port: Number(env.FRONTEND_PORT || 5173), proxy: { "/api": apiTarget } },
  };
});
