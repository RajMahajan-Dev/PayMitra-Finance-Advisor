import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { login, DEMO_EMAIL, DEMO_PASSWORD } from "../utils/auth";
import AiStatusBadge from "../components/AiStatusBadge";

export default function Login() {
  const navigate = useNavigate();
  const [email, setEmail] = useState(DEMO_EMAIL);
  const [password, setPassword] = useState(DEMO_PASSWORD);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function doLogin(e, useDemo) {
    if (e) e.preventDefault();
    setLoading(true);
    setError("");
    try {
      await login(useDemo ? DEMO_EMAIL : email, useDemo ? DEMO_PASSWORD : password);
      navigate("/app");
    } catch (err) {
      setError(err.message || "Login failed. Please try the demo account.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#f6f5f1] px-4 py-10">
      <div className="w-full max-w-md bg-white rounded-3xl shadow-xl p-8">
        <Link to="/" className="text-sm text-gray-500 hover:text-gray-900">
          ← Back to home
        </Link>
        <h1 className="text-3xl font-bold mt-4">
          Pay<span className="font-semibold">Mitra</span> Login
        </h1>
        <p className="text-gray-600 mt-2">
          This project is open for recruiters. Use the demo account below, no
          signup needed.
        </p>

        <div className="mt-5 rounded-2xl bg-yellow-50 border border-yellow-200 p-4 text-sm">
          <div className="font-semibold text-gray-900">Demo account</div>
          <div className="mt-1 text-gray-700">
            ID: <code className="font-mono">{DEMO_EMAIL}</code>
            <br />
            Password: <code className="font-mono">{DEMO_PASSWORD}</code>
          </div>
          <button
            onClick={() => doLogin(null, true)}
            disabled={loading}
            className="mt-3 w-full py-3 rounded-xl bg-black text-white font-semibold hover:scale-[1.01] transition disabled:opacity-60"
          >
            {loading ? "Logging in..." : "Use demo account"}
          </button>
        </div>

        <form onSubmit={(e) => doLogin(e, false)} className="mt-6 space-y-4">
          <div>
            <label className="text-sm font-medium">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full border rounded-xl p-3 mt-1"
              autoComplete="username"
            />
          </div>
          <div>
            <label className="text-sm font-medium">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full border rounded-xl p-3 mt-1"
              autoComplete="current-password"
            />
          </div>
          {error && <p className="text-sm text-red-600">{error}</p>}
          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 rounded-xl bg-yellow-400 text-black font-semibold hover:bg-yellow-500 transition disabled:opacity-60"
          >
            {loading ? "Logging in..." : "Login"}
          </button>
        </form>

        <div className="mt-6 flex justify-center">
          <AiStatusBadge />
        </div>
      </div>
    </div>
  );
}
