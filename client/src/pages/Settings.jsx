import React, { useEffect, useState } from "react";
import { Sun, Moon, Database, RefreshCcw, Brain, Settings2, User, LogOut } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useTheme } from "../hooks/useTheme";
import { API_URL } from "../utils/api";
import { DEMO_EMAIL, logout } from "../utils/auth";
import AiStatusBadge from "../components/AiStatusBadge";

const Settings = () => {
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  const [health, setHealth] = useState(null);
  const [checking, setChecking] = useState(false);

  const checkBackend = async () => {
    setChecking(true);
    try {
      const res = await fetch(`${API_URL}/health`);
      setHealth(await res.json());
    } catch {
      setHealth({ status: "offline", ai_configured: false });
    } finally {
      setChecking(false);
    }
  };

  useEffect(() => { checkBackend(); }, []);

  const handleThemeChange = (mode) => {
    if (mode === "light") toggleTheme("light");
    else if (mode === "dark") toggleTheme("dark");
    else {
      const systemDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
      toggleTheme(systemDark ? "dark" : "light");
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 p-8">
      <div className="max-w-5xl mx-auto space-y-10">
        <div className="flex items-center gap-3 mb-6">
          <Settings2 className="w-8 h-8 text-indigo-600 dark:text-indigo-400" />
          <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100">
            PayMitra Settings
          </h1>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl shadow p-6">
          <h2 className="text-xl font-semibold mb-4 text-gray-800 dark:text-gray-200 flex items-center gap-2">
            <Sun className="w-5 h-5 text-yellow-500" /> Theme Preference
          </h2>
          <div className="flex gap-4">
            {["light", "dark", "system"].map((mode) => (
              <button
                key={mode}
                onClick={() => handleThemeChange(mode)}
                className={`flex items-center gap-2 px-5 py-2 rounded-lg font-medium border transition-all ${theme === mode
                    ? "bg-indigo-600 text-white"
                    : "bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200"
                  }`}
              >
                {mode === "light" && <Sun size={18} />}
                {mode === "dark" && <Moon size={18} />}
                {mode === "system" && <Settings2 size={18} />}
                {mode.charAt(0).toUpperCase() + mode.slice(1)}
              </button>
            ))}
          </div>
        </div>

        <div className="grid md:grid-cols-2 gap-6">
          <div className="bg-white dark:bg-gray-800 rounded-xl shadow p-6">
            <h2 className="text-xl font-semibold text-gray-800 dark:text-gray-200 flex items-center gap-2 mb-3">
              <Database className="w-5 h-5 text-green-500" /> Backend Connection
            </h2>
            <p className="text-gray-600 dark:text-gray-300 mb-4">
              Flask API on this domain: <code className="bg-gray-100 dark:bg-gray-700 px-2 py-1 rounded">/api/health</code>
            </p>
            <div className="flex items-center justify-between">
              <AiStatusBadge />
              <button
                onClick={checkBackend}
                className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-all"
              >
                <RefreshCcw size={18} /> {checking ? "Checking..." : "Check Status"}
              </button>
            </div>
            {health && (
              <p className="text-sm text-gray-500 mt-3">
                Status: {health.status}
                {health.model ? ` · Model: ${health.model}` : ""}
              </p>
            )}
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-xl shadow p-6">
            <h2 className="text-xl font-semibold text-gray-800 dark:text-gray-200 flex items-center gap-2 mb-3">
              <Brain className="w-5 h-5 text-purple-500" /> AI Model
            </h2>
            <p className="text-gray-600 dark:text-gray-300">
              Google Gemini powers statement extraction, the AI loan advisor
              and Future Advisor recommendations. If the AI quota is
              exhausted, built-in fallback plans are shown instead of errors.
            </p>
          </div>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-xl shadow p-6">
          <h2 className="text-xl font-semibold mb-4 text-gray-800 dark:text-gray-200 flex items-center gap-2">
            <User className="w-5 h-5 text-blue-500" /> Demo Account
          </h2>
          <p className="text-gray-600 dark:text-gray-300 mb-4">
            You are using the public demo account <code className="bg-gray-100 dark:bg-gray-700 px-2 py-1 rounded">{DEMO_EMAIL}</code>.
            Your analysis is saved only in this browser.
          </p>
          <button
            onClick={() => { logout(); navigate("/login"); }}
            className="flex items-center gap-2 px-4 py-2 bg-black text-white rounded-lg hover:bg-gray-900 transition-all"
          >
            <LogOut size={18} /> Logout
          </button>
        </div>
      </div>
    </div>
  );
};

export default Settings;
