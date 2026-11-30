
import React, { useEffect, useState } from "react";
import { LogOut, ShieldCheck } from "lucide-react";

import App from "./App.jsx";
import Login from "./Login.jsx";

export default function AuthGate() {
  const [loading, setLoading] = useState(true);
  const [authenticated, setAuthenticated] = useState(false);
  const [demoMode, setDemoMode] = useState(true);
  const [error, setError] = useState("");

  async function checkSession() {
    try {
      const response = await fetch("/api/auth/status", {
        credentials: "same-origin",
        cache: "no-store"
      });

      if (!response.ok) {
        throw new Error("Unable to verify session.");
      }

      const data = await response.json();

      setDemoMode(data.demo_mode);
      setAuthenticated(data.authenticated);
      setError("");

    } catch (err) {
      setAuthenticated(false);
      setError("Unable to connect to authentication server.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    checkSession();

    const timer = setInterval(checkSession, 15000);

    return () => clearInterval(timer);
  }, []);

  async function handleLogout() {
    try {
      const response = await fetch("/api/auth/logout", {
        method: "POST",
        credentials: "same-origin"
      });

      if (!response.ok) {
        throw new Error("Logout failed.");
      }

      window.speechSynthesis?.cancel();

      setAuthenticated(false);
      setError("");

    } catch (err) {
      setError("Logout failed. Please try again.");
    }
  }

  if (loading || error) {
    return (
      <div style={{
        minHeight: "100vh",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        background: "#080d19",
        color: "#f8fafc",
        gap: "18px"
      }}>
        <ShieldCheck size={48} color="#60a5fa" />

        <h2>OmniVision AI</h2>

        <p>
          {error || "Verifying your session..."}
        </p>

        {error && (
          <button onClick={checkSession}>
            Retry
          </button>
        )}
      </div>
    );
  }

  if (!authenticated) {
    return <Login onLogin={checkSession} />;
  }

  return (
    <>
      <App />

      {demoMode && (
        <button
          onClick={handleLogout}
          style={{
            position: "fixed",
            bottom: "20px",
            right: "20px",
            zIndex: 9999,
            display: "flex",
            alignItems: "center",
            gap: "8px",
            padding: "12px 18px",
            border: "1px solid #ef4444",
            borderRadius: "12px",
            background: "#991b1b",
            color: "#ffffff",
            fontWeight: 600,
            cursor: "pointer",
            boxShadow: "0 5px 20px rgba(0,0,0,0.3)"
          }}
        >
          <LogOut size={18} />
          Logout
        </button>
      )}
    </>
  );
}
