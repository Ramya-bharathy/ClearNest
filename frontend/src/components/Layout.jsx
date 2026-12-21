import { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../auth.jsx";
import Icon, { Logo } from "./Icon.jsx";

const NAV = {
  resident: [
    { to: "/resident", label: "Dashboard", icon: "home", end: true },
    { to: "/resident/new", label: "New complaint", icon: "plus" },
    { to: "/resident/complaints", label: "My complaints", icon: "list" },
  ],
  admin: [
    { to: "/admin", label: "Complaints", icon: "inbox", end: true },
    { to: "/admin/analytics", label: "Analytics", icon: "chart" },
  ],
};

export default function Layout({ children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const initials = user.name.split(" ").map((p) => p[0]).slice(0, 2).join("").toUpperCase();

  return (
    <div className="shell">
      <aside className={`sidebar ${open ? "open" : ""}`}>
        <Logo light />
        <nav className="nav">
          {NAV[user.role].map((n) => (
            <NavLink key={n.to} to={n.to} end={n.end} onClick={() => setOpen(false)}
                     className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
              <Icon name={n.icon} /> {n.label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-foot">
          <div className="user-chip">
            <span className="avatar">{initials}</span>
            <div>
              <strong>{user.name}</strong>
              <small>{user.role === "admin" ? "Administrator" : [user.building, user.flat].filter(Boolean).join(" · ") || "Resident"}</small>
            </div>
          </div>
          <button className="btn btn-ghost-light" onClick={() => { logout(); navigate("/login"); }}>
            <Icon name="logout" /> Sign out
          </button>
        </div>
      </aside>
      {open && <div className="scrim" onClick={() => setOpen(false)} />}
      <div className="main">
        <header className="topbar">
          <button className="icon-btn menu-btn" onClick={() => setOpen(true)} aria-label="Open menu"><Icon name="menu" size={22} /></button>
          <Logo />
        </header>
        <main className="content">{children}</main>
      </div>
    </div>
  );
}
