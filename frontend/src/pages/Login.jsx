
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth.jsx";

export function AuthShell({ title, subtitle, children }) {
  return (
    <div className="auth-screen">
      <header className="auth-topbar">
        <Link to="/login" className="auth-brand">
          ClearNest<span>.</span>
        </Link>
        <div className="auth-topbar-label">
          Apartment Management System
        </div>
      </header>

      <main className="auth-main">
        <section className="auth-intro">
          <div className="auth-eyebrow">
            SMARTER LIVING STARTS HERE
          </div>

          <h1>
            A better way to
            <br />
            manage your <span>community.</span>
          </h1>

          <p>
            Report apartment issues, track complaints and stay updated
            until they're resolved.
          </p>

          <div className="auth-features">
            <span>✓ Report Issues</span>
            <span>✓ Track Progress</span>
            <span>✓ Build Community</span>
          </div>
        </section>

        <section className="auth-form-area">
          <div className="auth-glass-card">
            <div className="auth-icon">⌂</div>

            <h2>{title}</h2>
            <p className="auth-subtitle">{subtitle}</p>

            {children}
          </div>
        </section>
      </main>

      <footer className="auth-footer">
        © 2026 ClearNest. Report. Categorise. Prioritise. Resolve.
      </footer>
    </div>
  );
}

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    email: "",
    password: "",
  });

  const [selectedRole, setSelectedRole] = useState("resident");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setError("");

    if (!form.email.trim() || !form.password) {
      setError("Please enter your email and password.");
      return;
    }

    setLoading(true);

    try {
      const user = await login(
        form.email.trim(),
        form.password
      );

      navigate(
        user.role === "admin" ? "/admin" : "/resident",
        { replace: true }
      );
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthShell
      title="Welcome back!"
      subtitle="Sign in to your account"
    >
      <div className="auth-role-tabs">
        <button
          type="button"
          className={selectedRole === "resident" ? "active" : ""}
          onClick={() => setSelectedRole("resident")}
        >
          Resident
        </button>

        <button
          type="button"
          className={selectedRole === "admin" ? "active" : ""}
          onClick={() => setSelectedRole("admin")}
        >
          Admin
        </button>
      </div>

      <form onSubmit={submit} noValidate>
        <label className="auth-input-group">
          <span>Email Address</span>
          <input
            type="email"
            autoComplete="username"
            value={form.email}
            onChange={(e) =>
              setForm({ ...form, email: e.target.value })
            }
            placeholder="Enter your email"
          />
        </label>

        <label className="auth-input-group">
          <span>Password</span>
          <input
            type="password"
            autoComplete="current-password"
            value={form.password}
            onChange={(e) =>
              setForm({ ...form, password: e.target.value })
            }
            placeholder="Enter your password"
          />
        </label>

        {error && (
          <div className="auth-error" role="alert">
            {error}
          </div>
        )}

        <button
          className="auth-submit"
          type="submit"
          disabled={loading}
        >
          {loading
            ? "Signing in..."
            : `Sign in as ${
                selectedRole === "admin" ? "Admin" : "Resident"
              } →`}
        </button>
      </form>

      <p className="auth-register">
  New resident? <Link to="/register">Activate your account</Link>
</p>
    </AuthShell>
  );
}
