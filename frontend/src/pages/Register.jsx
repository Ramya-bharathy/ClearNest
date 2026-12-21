
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth.jsx";
import { useToast } from "../toast.jsx";
import { AuthShell } from "./Login.jsx";

export default function Register() {
  const { activateResident } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    login_id: "",
    name: "",
    password: "",
  });

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const set = (key) => (e) =>
    setForm((previous) => ({ ...previous, [key]: e.target.value }));

  async function submit(e) {
    e.preventDefault();
    setError("");

    if (!/^[a-d][1-4]0[1-4]@clearnest\.local$/i.test(form.login_id.trim())) {
      return setError("Enter your assigned flat login ID.");
    }

    if (form.name.trim().length < 2) {
      return setError("Please enter your full name.");
    }

    if (form.password.length < 8 || form.password.length > 72) {
      return setError("Password must be between 8 and 72 characters.");
    }

    setLoading(true);

    try {
      await activateResident({
        login_id: form.login_id.trim().toLowerCase(),
        name: form.name.trim(),
        password: form.password,
      });

      toast("Account activated successfully!");
      navigate("/resident", { replace: true });
    } catch (err) {
      setError(err.message || "Registration failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AuthShell
      title="Create your resident account"
      subtitle="Enter your assigned flat login ID and create your shared household password."
    >
      <form onSubmit={submit} noValidate>
        <label className="field">
          <span>Assigned flat login ID</span>
          <input
            value={form.login_id}
            onChange={set("login_id")}
            placeholder="a101@clearnest.local"
            autoComplete="username"
          />
        </label>

        <label className="field">
          <span>Resident name</span>
          <input
            value={form.name}
            onChange={set("name")}
            placeholder="Your full name"
            autoComplete="name"
          />
        </label>

        <label className="field">
          <span>Create shared flat password</span>
          <input
            type="password"
            value={form.password}
            onChange={set("password")}
            placeholder="At least 8 characters"
            autoComplete="new-password"
          />
        </label>

        {error && (
          <div className="alert alert-error" role="alert">
            {error}
          </div>
        )}

        <button className="btn btn-primary btn-block" disabled={loading}>
          {loading ? "Creating account…" : "Create account"}
        </button>
      </form>

      <p className="auth-alt">
        Already registered? <Link to="/login">Sign in</Link>
      </p>
    </AuthShell>
  );
}
