import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, saveAuth } from "../api.js";

export default function AuthPage({ onAuth }) {
  const [mode, setMode] = useState("login"); // "login" or "register"
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();

  const set = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const data =
        mode === "login"
          ? await api.login(form.email, form.password)
          : await api.register(form.name, form.email, form.password);
      saveAuth(data);
      onAuth(data.user);
      navigate("/");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-layout">
      <section className="auth-hero">
        <h1>Practice the answer. See exactly how it landed.</h1>
        <p>Speak your answer to an interview question and get feedback built only on what can be measured.</p>
        <ul className="measure-list">
          <li>How relevant your answer is to the question</li>
          <li>Which expected keywords you covered</li>
          <li>Your speaking speed in words per minute</li>
          <li>Filler words like "um", "uh" and "like"</li>
          <li>Pauses in your delivery</li>
        </ul>
      </section>

      <section className="auth-panel">
        <div className="auth-form">
          <h2>{mode === "login" ? "Welcome back" : "Create your account"}</h2>
          <p className="muted">
            {mode === "login" ? "Log in to continue practicing." : "It takes a few seconds."}
          </p>
          <form onSubmit={submit}>
            {mode === "register" && (
              <label>
                Name
                <input value={form.name} onChange={set("name")} required />
              </label>
            )}
            <label>
              Email
              <input type="email" value={form.email} onChange={set("email")} required />
            </label>
            <label>
              Password {mode === "register" && <span className="muted">(at least 6 characters)</span>}
              <input type="password" value={form.password} onChange={set("password")} required minLength={mode === "register" ? 6 : 1} />
            </label>
            {error && <div className="error">{error}</div>}
            <button className="btn" disabled={busy}>
              {busy ? "Please wait..." : mode === "login" ? "Log in" : "Create account"}
            </button>
          </form>
          <p className="muted">
            {mode === "login" ? "New here? " : "Already have an account? "}
            <button
              className="link"
              onClick={() => {
                setMode(mode === "login" ? "register" : "login");
                setError("");
              }}
            >
              {mode === "login" ? "Create an account" : "Log in"}
            </button>
          </p>
        </div>
      </section>
    </div>
  );
}
