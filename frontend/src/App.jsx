import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth.jsx";
import Layout from "./components/Layout.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";
import ResidentDashboard from "./pages/ResidentDashboard.jsx";
import NewComplaint from "./pages/NewComplaint.jsx";
import MyComplaints from "./pages/MyComplaints.jsx";
import ComplaintDetail from "./pages/ComplaintDetail.jsx";
import AdminDashboard from "./pages/AdminDashboard.jsx";
import Analytics from "./pages/Analytics.jsx";

// Redirects to /login when not signed in, and to the user's own home when the role is wrong.
function Protected({ role, children }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  if (role && user.role !== role) return <Navigate to={user.role === "admin" ? "/admin" : "/resident"} replace />;
  return <Layout>{children}</Layout>;
}

const home = (user) => (user ? (user.role === "admin" ? "/admin" : "/resident") : "/login");

export default function App() {
  const { user } = useAuth();
  return (
    <Routes>
      <Route path="/" element={<Navigate to={home(user)} replace />} />
      <Route path="/login" element={user ? <Navigate to={home(user)} replace /> : <Login />} />
      <Route path="/register" element={user ? <Navigate to={home(user)} replace /> : <Register />} />

      <Route path="/resident" element={<Protected role="resident"><ResidentDashboard /></Protected>} />
      <Route path="/resident/new" element={<Protected role="resident"><NewComplaint /></Protected>} />
      <Route path="/resident/complaints" element={<Protected role="resident"><MyComplaints /></Protected>} />
      <Route path="/resident/complaints/:id" element={<Protected role="resident"><ComplaintDetail /></Protected>} />

      <Route path="/admin" element={<Protected role="admin"><AdminDashboard /></Protected>} />
      <Route path="/admin/analytics" element={<Protected role="admin"><Analytics /></Protected>} />
      <Route path="/admin/complaints/:id" element={<Protected role="admin"><ComplaintDetail /></Protected>} />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
