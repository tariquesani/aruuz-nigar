import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Built files go to the Flask app's static folder, so the app (and the
// PyInstaller desktop build) serves the studio without Node installed.
export default defineConfig({
  plugins: [react()],
  base: "/static/studio/",
  build: {
    outDir: "../web/static/studio",
    emptyOutDir: true,
    chunkSizeWarningLimit: 400,
  },
  server: {
    port: 5173,
    // the Flask app on :5000 answers the API and serves the Urdu font
    proxy: { "/api": "http://127.0.0.1:5000", "/static/fonts": "http://127.0.0.1:5000" },
  },
});
