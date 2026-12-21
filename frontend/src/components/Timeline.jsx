import { formatDate } from "../api.js";

export default function Timeline({ events }) {
  return (
    <ol className="timeline">
      {events.map((e, i) => (
        <li key={i} className={`tl-item tl-${e.event}`}>
          <span className="tl-dot" />
          <div>
            <strong>{e.label}</strong>
            {e.old_status && e.new_status && e.old_status !== e.new_status && <span className="tl-change"> {e.old_status} → {e.new_status}</span>}
            <div className="muted small">{formatDate(e.at)}{e.by ? ` · ${e.by}` : ""}</div>
            {e.note && e.event !== "submitted" && <p className="tl-note">{e.note}</p>}
          </div>
        </li>
      ))}
    </ol>
  );
}
