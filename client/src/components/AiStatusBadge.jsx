import React, { useEffect, useState } from "react";
import { API_URL } from "../utils/api";

// Live backend/AI status, driven by the Flask /health endpoint.
export default function AiStatusBadge() {
  const [state, setState] = useState("checking");

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const res = await fetch(`${API_URL}/health`);
        const data = await res.json();
        if (cancelled) return;
        setState(res.ok && data.ai_configured ? "ai" : "fallback");
      } catch {
        if (!cancelled) setState("offline");
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const styles = {
    checking: "bg-gray-100 text-gray-600 border-gray-200",
    ai: "bg-emerald-50 text-emerald-700 border-emerald-200",
    fallback: "bg-amber-50 text-amber-700 border-amber-200",
    offline: "bg-red-50 text-red-700 border-red-200",
  };
  const labels = {
    checking: "Checking AI status...",
    ai: "● AI connected (Gemini)",
    fallback: "● Backend live, AI key pending",
    offline: "● Backend offline",
  };

  return (
    <span className={`inline-flex items-center px-3 py-1 rounded-full border text-xs font-medium ${styles[state]}`}>
      {labels[state]}
    </span>
  );
}
