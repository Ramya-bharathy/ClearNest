import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";
import { useAuth } from "../auth.jsx";
import { Confidence, CategoryBadge, UrgentBadge } from "../components/Badges.jsx";
import Icon from "../components/Icon.jsx";
import { useToast } from "../toast.jsx";

const MAX_MB = 5;

export default function NewComplaint() {
  const { user } = useAuth();
  const toast = useToast();
  const [form, setForm] = useState({ title: "", description: "", building: user.building || "", floor: user.floor || "", location: "" });
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [errors, setErrors] = useState({});
  const [serverError, setServerError] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  useEffect(() => {
    if (!file) return setPreview(null);
    const url = URL.createObjectURL(file);
    setPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  function pickFile(e) {
    const f = e.target.files[0];
    if (!f) return setFile(null);
    if (!["image/jpeg", "image/png", "image/webp"].includes(f.type)) { setErrors({ ...errors, image: "Use a JPG, PNG or WebP image." }); return; }
    if (f.size > MAX_MB * 1024 * 1024) { setErrors({ ...errors, image: `Image must be smaller than ${MAX_MB} MB.` }); return; }
    setErrors({ ...errors, image: undefined });
    setFile(f);
  }

  async function submit(e) {
    e.preventDefault();
    const errs = {};
    if (form.title.trim().length < 3) errs.title = "Title must be at least 3 characters.";
    if (form.description.trim().length < 10) errs.description = "Please describe the problem in at least 10 characters.";
    setErrors(errs); setServerError("");
    if (Object.keys(errs).length) return;
    const fd = new FormData();
    fd.append("title", form.title.trim());
    fd.append("description", form.description.trim());
    ["building", "floor", "location"].forEach((k) => form[k].trim() && fd.append(k, form[k].trim()));
    if (file) fd.append("image", file);
    setLoading(true);
    try {
      const created = await api.createComplaint(fd);
      setResult(created);
      toast("Complaint submitted successfully.");
    } catch (err) {
      setServerError(err.message);
    } finally {
      setLoading(false);
    }
  }

  if (result) {
    return (
      <div className="page narrow">
        <div className="card success-card">
          <span className="empty-icon ok"><Icon name="check" size={28} /></span>
          <h1>Complaint submitted</h1>
          <p className="muted">Our AI has analysed your complaint. Status: <strong>Open</strong>.</p>
          <div className="ai-result">
            <div><span className="muted small">Predicted category</span><div><CategoryBadge category={result.category} /> <UrgentBadge complaint={result} /></div></div>
            <Confidence value={result.confidence} low={result.low_confidence} />
          </div>
          {result.is_urgent && <div className="alert alert-error">Flagged as urgent: {result.urgency_reasons.join(" ")} Administrators have been alerted. If anyone is in immediate danger, call the emergency services now.</div>}
          <div className="row">
            <Link className="btn btn-primary" to={`/resident/complaints/${result.id}`}>Track this complaint</Link>
            <button className="btn" onClick={() => { setResult(null); setForm({ ...form, title: "", description: "", location: "" }); setFile(null); }}>Submit another</button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="page narrow">
      <div className="page-head"><div><h1>New complaint</h1><p className="muted">Describe the problem. We will categorise it and check whether it is urgent.</p></div></div>
      <form className="card" onSubmit={submit} noValidate>
        <label className="field"><span>Title</span>
          <input value={form.title} onChange={set("title")} maxLength={150} placeholder="e.g. Lift stuck between floors" />
          {errors.title && <em className="field-error">{errors.title}</em>}
        </label>
        <label className="field"><span>Description</span>
          <textarea rows={5} value={form.description} onChange={set("description")} maxLength={2000} placeholder="What is happening, since when, and how serious is it?" />
          {errors.description && <em className="field-error">{errors.description}</em>}
        </label>
        <div className="grid-3">
          <label className="field"><span>Building / Block</span><input value={form.building} onChange={set("building")} placeholder="Block A" /></label>
          <label className="field"><span>Floor</span><input value={form.floor} onChange={set("floor")} placeholder="3" /></label>
          <label className="field"><span>Exact location</span><input value={form.location} onChange={set("location")} placeholder="Near lift lobby" /></label>
        </div>
        <div className="field"><span>Photo (optional)</span>
          <label className="upload">
            <Icon name="camera" size={22} />
            <span>{file ? file.name : "Choose a JPG, PNG or WebP image (max 5 MB)"}</span>
            <input type="file" accept="image/jpeg,image/png,image/webp" onChange={pickFile} hidden />
          </label>
          {errors.image && <em className="field-error">{errors.image}</em>}
          {preview && <div className="preview"><img src={preview} alt="Selected upload preview" /><button type="button" className="btn btn-small" onClick={() => setFile(null)}>Remove</button></div>}
        </div>
        {serverError && <div className="alert alert-error" role="alert">{serverError}</div>}
        <button className="btn btn-primary" disabled={loading}>{loading ? "Submitting…" : "Submit complaint"}</button>
      </form>
    </div>
  );
}
