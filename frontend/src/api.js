// All communication with the FastAPI backend goes through this file.
const TOKEN_KEY = "clearnest_token";
const USER_KEY = "clearnest_user";

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const getStoredUser = () => {
  try { return JSON.parse(localStorage.getItem(USER_KEY)); } catch { return null; }
};
export function saveSession(token, user) {
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}
export function clearSession() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

// Turns FastAPI error bodies (string or list of validation errors) into one readable message.
function errorMessage(data, status) {
  const d = data?.detail;
  if (typeof d === "string") return d;
  if (Array.isArray(d)) {
    return d.map((e) => `${(e.loc || []).slice(1).join(".") || "field"}: ${e.msg}`).join("; ");
  }
  return `Request failed (${status})`;
}

async function request(path, { method = "GET", body, form, params } = {}) {
  const headers = {};
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  let payload;
  if (form instanceof URLSearchParams || form instanceof FormData) payload = form;
  else if (body !== undefined) { headers["Content-Type"] = "application/json"; payload = JSON.stringify(body); }

  let url = path;
  if (params) {
    const qs = new URLSearchParams(Object.entries(params).filter(([, v]) => v !== "" && v != null));
    if ([...qs].length) url += `?${qs}`;
  }
  let res;
  try {
    res = await fetch(url, { method, headers, body: payload });
  } catch {
    throw new Error("Cannot reach the server. Is the backend running on port 8000?");
  }
  let data = null;
  try { data = await res.json(); } catch { /* empty body */ }
  if (res.status === 401 && token && !path.includes("/auth/login")) {
    clearSession();
    window.location.assign("/login");
  }
  if (!res.ok) throw new Error(errorMessage(data, res.status));
  return data;
}

export const api = {
  login: (email, password) => request("/api/auth/login", { method: "POST", form: new URLSearchParams({ username: email, password }) }),
  activateResident: (body) => request("/api/auth/activate", { method: "POST", body }),
  myComplaints: () => request("/api/complaints/mine"),
  createComplaint: (formData) => request("/api/complaints", { method: "POST", form: formData }),
  complaint: (id) => request(`/api/complaints/${id}`),
  allComplaints: (params) => request("/api/complaints", { params }),
  updateStatus: (id, body) => request(`/api/complaints/${id}/status`, { method: "PATCH", body }),
  feedback: (id, body) => request(`/api/complaints/${id}/feedback`, { method: "POST", body }),
  reopen: (id, reason) => request(`/api/complaints/${id}/reopen`, { method: "POST", body: { reason } }),
  decideReopen: (id, approve, note) => request(`/api/complaints/${id}/reopen-decision`, { method: "PATCH", body: { approve, note } }),
  analytics: () => request("/api/analytics"),
  urgencyRules: () => request("/api/urgency/rules"),
};

export function formatDate(iso) {
  if (!iso) return "—";
  return new Date(iso).toLocaleString(undefined, { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });
}
