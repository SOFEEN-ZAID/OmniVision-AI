
import React, { useState } from "react";
import {
  Eye,
  EyeOff,
  LockKeyhole,
  User,
  ShieldCheck,
  ScanEye
} from "lucide-react";

import "./Login.css";

export default function Login({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleLogin(event) {
    event.preventDefault();
    setError("");
    setLoading(true);

    try {
      const response = await fetch("/api/auth/login", {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          username,
          password
        })
      });

      if (response.status === 429) {
        throw new Error(
          "Too many attempts. Please try again later."
        );
      }

      if (!response.ok) {
        throw new Error("Unable to sign in.");
      }

      setPassword("");
      onLogin();

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="omni-login-page">
      <div className="omni-login-card">

        <div className="omni-login-logo">
          <ScanEye size={42} />
        </div>

        <h1>OmniVision AI</h1>

        <p className="omni-login-subtitle">
          Multimodal Visual Intelligence Platform
        </p>

        <div className="omni-login-badge">
          <ShieldCheck size={15} />
          AUTHORIZED GUEST ACCESS
        </div>

        <form onSubmit={handleLogin}>

          <label htmlFor="omni-username">
            Username
          </label>

          <div className="omni-login-input">
            <User size={19} />

            <input
              id="omni-username"
              type="text"
              placeholder="Enter username"
              value={username}
              autoComplete="username"
              maxLength={100}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>

          <label htmlFor="omni-password">
            Password
          </label>

          <div className="omni-login-input">
            <LockKeyhole size={19} />

            <input
              id="omni-password"
              type={showPassword ? "text" : "password"}
              placeholder="Enter password"
              value={password}
              autoComplete="current-password"
              maxLength={256}
              onChange={(e) => setPassword(e.target.value)}
              required
            />

            <button
              type="button"
              className="omni-password-toggle"
              aria-label={showPassword ? "Hide password" : "Show password"}
              onClick={() => setShowPassword(!showPassword)}
            >
              {showPassword
                ? <EyeOff size={19} />
                : <Eye size={19} />}
            </button>
          </div>

          {error && (
            <div className="omni-login-error" role="alert">
              {error}
            </div>
          )}

          <button
            type="submit"
            className="omni-login-button"
            disabled={loading}
          >
            {loading ? "Signing in..." : "Access OmniVision AI"}
          </button>

        </form>

        <div className="omni-login-footer">
          <ShieldCheck size={16} />
          Authorized users only
        </div>

        <p className="omni-login-version">
          OMNIVISION AI — VERSION 8.0
        </p>

      </div>
    </div>
  );
}
