import { Link } from "react-router-dom";
import { formatDate } from "../api.js";
import { CategoryBadge, StatusBadge, UrgentBadge } from "./Badges.jsx";

export default function ComplaintCard({ complaint: c, to }) {
  return (
    <Link to={to} className={`complaint-card ${c.is_urgent ? "is-urgent" : ""}`}>
      <div className="cc-top">
        <h3>{c.title}</h3>
        <StatusBadge status={c.status} />
      </div>
      <p className="cc-desc">{c.description}</p>
      <div className="cc-meta">
        <CategoryBadge category={c.category} />
        <UrgentBadge complaint={c} />
        {c.reopen_requested && <span className="badge recurring">Reopen requested</span>}
        <span className="muted small">#{c.id} · {formatDate(c.created_at)}</span>
      </div>
    </Link>
  );
}
