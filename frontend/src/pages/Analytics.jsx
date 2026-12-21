import { useState } from "react";
import { Link } from "react-router-dom";
import { api, formatDate } from "../api.js";
import { Donut, BarChart } from "../components/Charts.jsx";
import { CategoryBadge, StatusBadge } from "../components/Badges.jsx";
import { EmptyState, ErrorBox, Spinner } from "../components/States.jsx";
import useLoad from "../useLoad.js";

function formatDuration(hours) {
  if (hours == null) return "—";
  if (hours < 1) return `${Math.round(hours * 60)} min`;
  if (hours < 48) return `${hours.toFixed(1)} hrs`;
  return `${(hours / 24).toFixed(1)} days`;
}

export default function Analytics() {
  const { data: s, loading, error, reload } = useLoad(api.analytics);
  const [rules, setRules] = useState(null);

  async function toggleRules() {
    if (rules) return setRules(null);
    try { setRules((await api.urgencyRules()).rules); } catch { setRules([]); }
  }

  return (
    <div className="page">
      <div className="page-head"><div><h1>Analytics</h1><p className="muted">Live figures calculated from the complaints database.</p></div></div>
      {loading && !s && <Spinner />}
      {error && <ErrorBox message={error} onRetry={reload} />}
      {s && (
        <>
          <div className="stat-grid">
            <div className="stat"><span className="stat-label">Total complaints</span><strong>{s.total}</strong></div>
            <div className="stat"><span className="stat-label">Average resolution time</span><strong>{formatDuration(s.avg_resolution_hours)}</strong><small className="muted">{s.resolved_count} resolved</small></div>
            <div className="stat warn"><span className="stat-label">Pending &gt; 3 days</span><strong>{s.pending_over_3_days.count}</strong></div>
            <div className="stat danger"><span className="stat-label">Urgent &amp; unresolved</span><strong>{s.urgent_open}</strong></div>
          </div>

          <div className="grid-2">
            <div className="card"><h3>Complaints by category</h3>{s.total === 0 ? <EmptyState title="No data yet" /> : <BarChart data={s.by_category} labelKey="category" valueKey="count" />}</div>
            <div className="card"><h3>Status breakdown</h3><Donut data={s.by_status} labelKey="status" valueKey="count" colors={["#f59e0b", "#6d4aff", "#22a06b"]} /></div>
          </div>

          <div className="card">
            <h3>Pending complaints older than 3 days</h3>
            {s.pending_over_3_days.count === 0 ? <EmptyState icon="check" title="Nothing overdue">Every unresolved complaint is under three days old.</EmptyState> : (
              <div className="table-wrap"><table className="table"><thead><tr><th>Complaint</th><th>Category</th><th>Status</th><th>Age</th><th>Submitted</th></tr></thead>
                <tbody>{s.pending_over_3_days.items.map((c) => (
                  <tr key={c.id}><td><Link to={`/admin/complaints/${c.id}`} className="row-title">#{c.id} {c.title}</Link></td><td><CategoryBadge category={c.category} /></td>
                    <td><StatusBadge status={c.status} /></td><td><strong>{c.age_days} days</strong></td><td className="small">{formatDate(c.created_at)}</td></tr>
                ))}</tbody></table></div>
            )}
          </div>

          <div className="card">
            <h3>Building-wise complaints</h3>
            {s.by_building.length === 0 ? <EmptyState icon="building" title="No location data yet">Building and floor details appear once residents provide them.</EmptyState> : (
              <div className="building-grid">
                {s.by_building.map((b) => (
                  <div className="building" key={b.building}>
                    <div className="building-head"><strong>{b.building}</strong><span>{b.count}</span></div>
                    <BarChart data={b.floors.map((f) => ({ ...f, label: `Floor ${f.floor}` }))} labelKey="label" valueKey="count" />
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="card">
            <div className="section-head"><h3>How urgency detection works</h3><button className="btn btn-small" onClick={toggleRules}>{rules ? "Hide rules" : "Show rules"}</button></div>
            <p className="muted small">A separate rule engine (plain Python keyword rules) scans each complaint. It is independent of the ML category.</p>
            {rules && <ul className="rules">{rules.map((r) => <li key={r.name}><code>{r.name}</code> {r.description}</li>)}</ul>}
          </div>
        </>
      )}
    </div>
  );
}
