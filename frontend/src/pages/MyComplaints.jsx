import { useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";
import ComplaintCard from "../components/ComplaintCard.jsx";
import { EmptyState, ErrorBox, Spinner } from "../components/States.jsx";
import useLoad from "../useLoad.js";

export default function MyComplaints() {
  const { data, loading, error, reload } = useLoad(api.myComplaints);
  const [status, setStatus] = useState("");
  const rows = (data || []).filter((c) => !status || c.status === status);

  return (
    <div className="page">
      <div className="page-head">
        <div><h1>My complaints</h1><p className="muted">Every complaint you have submitted, newest first.</p></div>
        <select value={status} onChange={(e) => setStatus(e.target.value)} aria-label="Filter by status">
          <option value="">All statuses</option><option>Open</option><option>In Progress</option><option>Resolved</option>
        </select>
      </div>
      {loading && <Spinner />}
      {error && <ErrorBox message={error} onRetry={reload} />}
      {data && rows.length === 0 && (
        <EmptyState title={data.length ? "No complaints with this status" : "You have not submitted any complaints"}>
          {!data.length && <Link to="/resident/new">Submit your first complaint</Link>}
        </EmptyState>
      )}
      <div className="card-list">{rows.map((c) => <ComplaintCard key={c.id} complaint={c} to={`/resident/complaints/${c.id}`} />)}</div>
    </div>
  );
}
