import { Link } from "react-router-dom";
import { api } from "../api.js";
import { useAuth } from "../auth.jsx";
import ComplaintCard from "../components/ComplaintCard.jsx";
import Icon from "../components/Icon.jsx";
import { EmptyState, ErrorBox, Spinner } from "../components/States.jsx";
import useLoad from "../useLoad.js";

export default function ResidentDashboard() {
  const { user } = useAuth();
  const { data, loading, error, reload } = useLoad(api.myComplaints);
  const count = (s) => data.filter((c) => c.status === s).length;

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1>Hello, {user.name.split(" ")[0]} 👋</h1>
          <p className="muted">
            Here is what is happening with your complaints.
          </p>
        </div>
        <Link to="/resident/new" className="btn btn-primary">
          <Icon name="plus" /> New complaint
        </Link>
      </div>

      {loading && <Spinner />}
      {error && <ErrorBox message={error} onRetry={reload} />}

      {data && (
        <>
          <div className="stat-grid">
            <div className="stat">
              <span className="stat-label">Open</span>
              <strong>{count("Open")}</strong>
            </div>
            <div className="stat">
              <span className="stat-label">In progress</span>
              <strong>{count("In Progress")}</strong>
            </div>
            <div className="stat">
              <span className="stat-label">Resolved</span>
              <strong>{count("Resolved")}</strong>
            </div>
            <div className="stat">
              <span className="stat-label">Total</span>
              <strong>{data.length}</strong>
            </div>
          </div>

          {data.some(
            (c) => c.status === "Resolved" && !c.reopen_requested
          ) && (
            <div className="alert alert-info">
              Some complaints are resolved. Open one to rate the fix or
              request a reopen if the issue is not solved.
            </div>
          )}

          <div className="section-head">
            <h2>Recent complaints</h2>
            <Link to="/resident/complaints">View all</Link>
          </div>

          {data.length === 0 ? (
            <EmptyState title="No complaints yet">
              Spotted a problem in your building? Submit a complaint and we
              will take it from there.
            </EmptyState>
          ) : (
            <div className="card-list">
              {data.slice(0, 4).map((c) => (
                <ComplaintCard
                  key={c.id}
                  complaint={c}
                  to={`/resident/complaints/${c.id}`}
                />
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}