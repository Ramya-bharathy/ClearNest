import Icon from "./Icon.jsx";

export const Spinner = ({ label = "Loading…" }) => (
  <div className="state"><span className="spinner" /><span>{label}</span></div>
);

export const EmptyState = ({ icon = "inbox", title, children }) => (
  <div className="state empty">
    <span className="empty-icon"><Icon name={icon} size={28} /></span>
    <strong>{title}</strong>
    {children && <p className="muted">{children}</p>}
  </div>
);

export const ErrorBox = ({ message, onRetry }) => (
  <div className="alert alert-error" role="alert">
    <span>{message}</span>
    {onRetry && <button className="btn btn-small" onClick={onRetry}>Retry</button>}
  </div>
);
