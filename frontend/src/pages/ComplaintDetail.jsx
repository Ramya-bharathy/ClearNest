import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, formatDate } from "../api.js";
import { useAuth } from "../auth.jsx";
import { CategoryBadge, Confidence, PriorityBadge, RecurringBadge, StatusBadge, UrgentBadge } from "../components/Badges.jsx";
import Icon from "../components/Icon.jsx";
import { ErrorBox, Spinner } from "../components/States.jsx";
import Timeline from "../components/Timeline.jsx";
import { useToast } from "../toast.jsx";
import useLoad from "../useLoad.js";

const STEPS = ["Open", "In Progress", "Resolved"];

function Progress({ status }) {
  const idx = STEPS.indexOf(status);
  return (
    <div className="progress">
      {STEPS.map((s, i) => (
        <div key={s} className={`p-step ${i <= idx ? "done" : ""} ${i === idx ? "current" : ""}`}>
          <span className="p-dot">{i < idx || status === "Resolved" ? <Icon name="check" size={12} /> : i + 1}</span>
          <span>{s}</span>
        </div>
      ))}
    </div>
  );
}

function AdminActions({ c, onDone }) {
  const toast = useToast();
  const [note, setNote] = useState("");
  const [desc, setDesc] = useState("");
  const [actions, setActions] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function run(fn, okMsg) {
    setBusy(true); setError("");
    try { await fn(); toast(okMsg); await onDone(); setNote(""); setDesc(""); setActions(""); }
    catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }

  if (c.reopen_requested) {
    return (
      <div className="card">
        <h3>Reopen request</h3>
        <p className="quote">“{c.reopen_reason}”</p>
        <label className="field"><span>Note to resident (optional)</span><input value={note} onChange={(e) => setNote(e.target.value)} /></label>
        {error && <div className="alert alert-error">{error}</div>}
        <div className="row">
          <button className="btn btn-primary" disabled={busy} onClick={() => run(() => api.decideReopen(c.id, true, note || null), "Complaint reopened.")}>Approve & reopen</button>
          <button className="btn" disabled={busy} onClick={() => run(() => api.decideReopen(c.id, false, note || null), "Reopen request declined.")}>Decline</button>
        </div>
      </div>
    );
  }
  if (c.status === "Resolved") return null;

  const next = c.status === "Open" ? "In Progress" : "Resolved";
  return (
    <div className="card">
      <h3>Update status</h3>
      <p className="muted small">Workflow: Open → In Progress → Resolved. Next step: <strong>{next}</strong>.</p>
      {next === "Resolved" && (
        <>
          <label className="field"><span>Resolution description *</span><textarea rows={3} value={desc} onChange={(e) => setDesc(e.target.value)} placeholder="What was the root cause and outcome?" /></label>
          <label className="field"><span>Actions taken *</span><textarea rows={3} value={actions} onChange={(e) => setActions(e.target.value)} placeholder="e.g. Replaced faulty washer, tested for 30 min" /></label>
        </>
      )}
      <label className="field"><span>Note (optional)</span><input value={note} onChange={(e) => setNote(e.target.value)} /></label>
      {error && <div className="alert alert-error" role="alert">{error}</div>}
      <button className="btn btn-primary" disabled={busy || (next === "Resolved" && (!desc.trim() || !actions.trim()))}
              onClick={() => run(() => api.updateStatus(c.id, { status: next, note: note || null, resolution_description: desc || null, actions_taken: actions || null }), `Status updated to ${next}.`)}>
        {busy ? "Saving…" : `Mark as ${next}`}
      </button>
    </div>
  );
}

function ResidentActions({ c, onDone }) {
  const toast = useToast();
  const [fb, setFb] = useState({ rating: 5, comment: "", issue_fixed: true });
  const [reason, setReason] = useState("");
  const [showReopen, setShowReopen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function run(fn, okMsg) {
    setBusy(true); setError("");
    try { await fn(); toast(okMsg); await onDone(); setShowReopen(false); setReason(""); }
    catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }

  if (c.status !== "Resolved") return null;
  return (
    <>
      {c.reopen_requested && <div className="alert alert-info">Your reopen request is waiting for an administrator to review it.</div>}
      {c.awaiting_feedback && !c.reopen_requested && (
        <div className="card">
          <h3>How was the resolution?</h3>
          <div className="stars" role="radiogroup" aria-label="Rating">
            {[1, 2, 3, 4, 5].map((n) => (
              <button key={n} type="button" className={`star ${n <= fb.rating ? "on" : ""}`} onClick={() => setFb({ ...fb, rating: n })} aria-label={`${n} star${n > 1 ? "s" : ""}`}><Icon name="star" size={26} /></button>
            ))}
          </div>
          <label className="field"><span>Was the issue properly fixed?</span>
            <select value={String(fb.issue_fixed)} onChange={(e) => setFb({ ...fb, issue_fixed: e.target.value === "true" })}>
              <option value="true">Yes, it is fixed</option><option value="false">No, it is not fixed</option>
            </select>
          </label>
          <label className="field"><span>Comments (optional)</span><textarea rows={3} value={fb.comment} onChange={(e) => setFb({ ...fb, comment: e.target.value })} /></label>
          {error && !showReopen && <div className="alert alert-error">{error}</div>}
          <button className="btn btn-primary" disabled={busy} onClick={() => run(() => api.feedback(c.id, { rating: fb.rating, comment: fb.comment || null, issue_fixed: fb.issue_fixed }), "Thanks for your feedback!")}>Submit feedback</button>
        </div>
      )}
      {!c.reopen_requested && (
        <div className="card">
          <h3>Not properly fixed?</h3>
          {!showReopen ? (
            <button className="btn" onClick={() => setShowReopen(true)}><Icon name="repeat" /> Request reopen</button>
          ) : (
            <>
              <label className="field"><span>Why should it be reopened? (min 10 characters)</span><textarea rows={3} value={reason} onChange={(e) => setReason(e.target.value)} /></label>
              {error && <div className="alert alert-error">{error}</div>}
              <div className="row">
                <button className="btn btn-primary" disabled={busy || reason.trim().length < 10} onClick={() => run(() => api.reopen(c.id, reason.trim()), "Reopen request sent.")}>Send request</button>
                <button className="btn" onClick={() => setShowReopen(false)}>Cancel</button>
              </div>
            </>
          )}
        </div>
      )}
    </>
  );
}

export default function ComplaintDetail() {
  const { id } = useParams();
  const { user } = useAuth();
  const isAdmin = user.role === "admin";
  const { data: c, loading, error, reload } = useLoad(() => api.complaint(id), [id]);
  const back = isAdmin ? "/admin" : "/resident/complaints";

  return (
    <div className="page">
      <Link to={back} className="back-link"><Icon name="back" size={16} /> Back</Link>
      {loading && !c && <Spinner />}
      {error && <ErrorBox message={error} onRetry={reload} />}
      {c && (
        <div className="detail-grid">
          <div className="detail-main">
            <div className="card">
              <div className="cc-top"><h1>{c.title}</h1><StatusBadge status={c.status} /></div>
              <div className="cc-meta">
                <CategoryBadge category={c.category} />
                <UrgentBadge complaint={c} />
                {isAdmin && <PriorityBadge level={c.priority} />}
                {isAdmin && <RecurringBadge complaint={c} />}
                {c.overdue && <span className="badge overdue"><Icon name="clock" size={13} /> Pending {c.age_days} days</span>}
              </div>
              <Progress status={c.status} />
              <p className="desc">{c.description}</p>
              {c.image_url && <a href={c.image_url} target="_blank" rel="noreferrer"><img className="complaint-img" src={c.image_url} alt="Complaint attachment" /></a>}
              <dl className="facts">
                <div><dt>Complaint ID</dt><dd>#{c.id}</dd></div>
                <div><dt>Submitted</dt><dd>{formatDate(c.created_at)}</dd></div>
                <div><dt>Last updated</dt><dd>{formatDate(c.updated_at)}</dd></div>
                <div><dt>Location</dt><dd>{[c.building, c.floor && `Floor ${c.floor}`, c.location].filter(Boolean).join(" · ") || "—"}</dd></div>
                {isAdmin && <div><dt>Resident</dt><dd>{c.resident_name} ({c.resident_email}){c.resident_flat ? ` · ${c.resident_flat}` : ""}</dd></div>}
                {c.reopen_count > 0 && <div><dt>Times reopened</dt><dd>{c.reopen_count}</dd></div>}
              </dl>
              <div className="ai-box">
                <strong>AI categorisation</strong>
                <div><CategoryBadge category={c.category} /> <Confidence value={c.confidence} low={c.low_confidence} /></div>
                <p className="muted small">Model confidence is an estimate of how sure the model is. It is not a guarantee that the category is correct.</p>
              </div>
              {c.is_urgent && (
                <div className="alert alert-error">
                  <div><strong>Urgent — flagged by safety rules</strong>
                    <ul>{c.urgency_reasons.map((r) => <li key={r}>{r}</li>)}</ul></div>
                </div>
              )}
              {isAdmin && c.recurring_with?.length > 0 && (
                <div className="alert alert-warn">
                  <div><strong>Recurring issue:</strong> similar complaints in the same category, building and floor in the last 30 days:
                    <ul>{c.recurring_with.map((o) => <li key={o.id}><Link to={`/admin/complaints/${o.id}`}>#{o.id} {o.title}</Link> ({o.status}, {formatDate(o.created_at)})</li>)}</ul></div>
                </div>
              )}
            </div>

            {c.resolutions.length > 0 && (
              <div className="card">
                <h3>Resolution records</h3>
                {c.resolutions.map((r, i) => (
                  <div key={r.id} className="resolution">
                    <div className="muted small">Resolution {i + 1} · {formatDate(r.resolved_at)} · by {r.resolved_by}</div>
                    <p><strong>What happened:</strong> {r.description}</p>
                    <p><strong>Actions taken:</strong> {r.actions_taken}</p>
                    {r.feedback && (
                      <div className="feedback-box">
                        <span className="stars-static">{"★".repeat(r.feedback.rating)}{"☆".repeat(5 - r.feedback.rating)}</span>
                        <span> {r.feedback.issue_fixed ? "Resident confirmed it was fixed" : "Resident says it is NOT fixed"}</span>
                        {r.feedback.comment && <p className="quote">“{r.feedback.comment}”</p>}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="detail-side">
            {isAdmin ? <AdminActions c={c} onDone={reload} /> : <ResidentActions c={c} onDone={reload} />}
            <div className="card"><h3>Activity timeline</h3><Timeline events={c.timeline} /></div>
          </div>
        </div>
      )}
    </div>
  );
}
