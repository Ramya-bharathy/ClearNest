import Icon from "./Icon.jsx";

const slug = (s) => s.toLowerCase().replace(/\s+/g, "-");

export const StatusBadge = ({ status }) => <span className={`badge status-${slug(status)}`}>{status}</span>;
export const PriorityBadge = ({ level }) => <span className={`badge prio-${slug(level)}`}>{level}</span>;
export const CategoryBadge = ({ category }) => <span className="badge cat">{category}</span>;

export function UrgentBadge({ complaint }) {
  if (!complaint.is_urgent) return null;
  return (
    <span className="badge urgent" title={complaint.urgency_reasons.join(" ")}>
      <Icon name="alert" size={13} /> Urgent
    </span>
  );
}

export function RecurringBadge({ complaint }) {
  if (!complaint.recurring) return null;
  return (
    <span className="badge recurring" title="Similar complaint(s) from the same category, building and floor in the last 30 days">
      <Icon name="repeat" size={13} /> Recurring ×{complaint.recurring_count + 1}
    </span>
  );
}

export function Confidence({ value, low }) {
  return (
    <span className="confidence" title="Model confidence is a probability estimate, not a guarantee the category is correct.">
      <span className="conf-bar"><span style={{ width: `${Math.min(value, 100)}%` }} /></span>
      {value}% confidence{low ? " · low, please review" : ""}
    </span>
  );
}
