import { API_URL } from "./api";

// Demo account, shown openly on the website for recruiters.
export const DEMO_EMAIL = "demo@paymitra.app";
export const DEMO_PASSWORD = "paymitra123";

const KEY = "paymitra_demo_session";

export function isLoggedIn() {
  try {
    return Boolean(localStorage.getItem(KEY));
  } catch {
    return false;
  }
}

export function logout() {
  try {
    localStorage.removeItem(KEY);
  } catch {
    // ignore
  }
}

export async function login(email, password) {
  try {
    const res = await fetch(`${API_URL}/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || "Login failed");
    localStorage.setItem(KEY, JSON.stringify({ email: data.email, token: data.token }));
    return data;
  } catch (err) {
    // If the backend is unreachable, still let the exact demo account in
    // so recruiters can see the UI; the AI status badge shows offline.
    if (
      err instanceof TypeError &&
      email.trim().toLowerCase() === DEMO_EMAIL &&
      password === DEMO_PASSWORD
    ) {
      localStorage.setItem(KEY, JSON.stringify({ email: DEMO_EMAIL, token: "demo-offline" }));
      return { ok: true, email: DEMO_EMAIL, offline: true };
    }
    throw err;
  }
}
