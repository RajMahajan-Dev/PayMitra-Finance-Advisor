// In production the Flask backend runs on the same Vercel domain under
// /api, so no external API URL is needed. In local dev, Vite proxies
// /api to the Flask server on port 5000 (see vite.config.js).
export const API_URL = import.meta.env.DEV
  ? import.meta.env.VITE_API_URL || "/api"
  : "/api";
