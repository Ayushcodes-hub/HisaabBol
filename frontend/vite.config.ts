import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "VITE_");

  console.log("HISAABBOL ENV DIAGNOSTIC:", {
    urlLoaded: Boolean(env.VITE_SUPABASE_URL),
    keyLoaded: Boolean(env.VITE_SUPABASE_PUBLISHABLE_KEY),
    apiLoaded: Boolean(env.VITE_API_URL),
  });

  return {
    plugins: [react()],
    envDir: process.cwd(),
    envPrefix: "VITE_",
  };
});
