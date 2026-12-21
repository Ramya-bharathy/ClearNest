import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api, formatDate } from "../api.js";
import { CategoryBadge, PriorityBadge, RecurringBadge, StatusBadge, UrgentBadge } from "../components/Badges.jsx";
import Icon from "../components/Icon.jsx";
import { EmptyState, ErrorBox, Spinner } from "../components/States.jsx";
import useLoad from "../useLoad.js";

const CATS = ["Plumbing", "Electrical", "Security", "Cleanliness", "Lift", "Other"];

export default function AdminDashboard() {
  const navigate = useNavigate();
  const [q, setQ] = useState("");
  const [debouncedQ, setDebouncedQ] = useState("");
  const [category, setCategory] = useState("");
  const [status, setStatus] = useState("");
  const [urgent, setUrgent] = useState("");
  useEffect(() => { const t = setTimeout(() => setDebouncedQ(q), 300); return () => clearTimeout(t); }, [q]);

  const { data, loading, error, reload } = useLoad(
    () => api.allComplaints({ q: debouncedQ, category, status, urgent }),
    [debouncedQ, category, status, urgent]
  );
  const urgentOpen = (data || []).filter((c) => c.is_urgent && c.status !== "Resolved").length;
  const reopenCount = (data || []).filter((c) => c.reopen_requested).length;
  const filtersOn = q || category || status || urgent;

  return (
    <div className="page">
      <div className="page-head"><div><h1>Complaints</h1><p className="muted">Sorted by priority: critical safety issues first.</p></div></div>

      <div className="stat-grid">
        <div className="stat"><span className="stat-label">Shown</span><strong>{data ? data.length : "—"}</strong></div>
        <div className="stat danger"><span className="stat-label">Urgent &amp; unresolved</span><strong>{data ? urgentOpen : "—"}</strong></div>
        <div className="stat warn"><span className="stat-label">Reopen requests</span><strong>{data ? reopenCount : "—"}</strong></div>
      </div>

      <div className="filters">
        <label className="search"><Icon name="search" size={16} /><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search title, description, location…" aria-label="Search complaints" /></label>
        <select value={category} onChange={(e) => setCategory(e.target.value)} aria-label="Filter by category"><option value="">All categories</option>{CATS.map((c) => <option key={c}>{c}</option>)}</select>
        <select value={status} onChange={(e) => setStatus(e.target.value)} aria-label="Filter by status"><option value="">All statuses</option><option>Open</option><option>In Progress</option><option>Resolved</option></select>
        <select value={urgent} onChange={(e) => setUrgent(e.target.value)} aria-label="Filter by urgency"><option value="">Urgent &amp; normal</option><option value="true">Urgent only</option><option value="false">Non-urgent only</option></select>
        {filtersOn && <button className="btn btn-small" onClick={() => { setQ(""); setCategory(""); setStatus(""); setUrgent(""); }}>Clear</button>}
      </div>

      {loading && !data && <Spinner />}
      {error && <ErrorBox message={error} onRetry={reload} />}
      {data && data.length === 0 && <EmptyState title="No complaints found">{filtersOn ? "Try changing or clearing the filters." : "New complaints will appear here."}</EmptyState>}
      {data && data.length > 0 && (
        <div className="table-wrap">
          <table className="table">
            <thead><tr><th>Priority</th><th>Complaint</th><th>Category</th><th>Status</th><th>Location</th><th>Submitted</th></tr></thead>
            <tbody>
              {data.map((c) => (
                <tr key={c.id} className={`${c.is_urgent ? "row-urgent" : ""} clickable`} onClick={() => navigate(`/admin/complaints/${c.id}`)}>
                  <td><PriorityBadge level={c.priority} /></td>
                  <td>
                    <Link to={`/admin/complaints/${c.id}`} onClick={(e) => e.stopPropagation()} className="row-title">#{c.id} {c.title}</Link>
                    <div className="cc-meta"><UrgentBadge complaint={c} /><RecurringBadge complaint={c} />
                      {c.overdue && <span className="badge overdue"><Icon name="clock" size={13} /> {c.age_days}d pending</span>}
                      {c.reopen_requested && <span className="badge recurring">Reopen requested</span>}</div>
                  </td>
                  <td><CategoryBadge category={c.category} /><div className="muted small">{c.confidence}%</div></td>
                  <td><StatusBadge status={c.status} /></td>
                  <td className="small">{[c.building, c.floor && `Fl ${c.floor}`].filter(Boolean).join(" · ") || "—"}<div className="muted">{c.resident_name}</div></td>
                  <td className="small">{formatDate(c.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
