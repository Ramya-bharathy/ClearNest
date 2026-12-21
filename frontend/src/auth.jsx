
import { createContext, useContext, useState } from "react";
import { api, clearSession, getStoredUser, getToken, saveSession } from "./api";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => (getToken() ? getStoredUser() : null));

  async function login(email, password) {
    const data = await api.login(email, password);
    saveSession(data.access_token, data.user);
    setUser(data.user);
    return data.user;
  }

  async function activateResident(body) {
    const data = await api.activateResident(body);
    saveSession(data.access_token, data.user);
    setUser(data.user);
    return data.user;
  }

  function logout() {
    clearSession();
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{ user, login, activateResident, logout }}>
      {children}
    </AuthContext.Provider>
  );
}
