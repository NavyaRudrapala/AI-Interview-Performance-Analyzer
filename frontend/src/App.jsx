import { useState } from "react";
import { Navigate, NavLink, Route, Routes, useNavigate } from "react-router-dom";
import { clearAuth, getUser } from "./api.js";
import AuthPage from "./pages/AuthPage.jsx";
import History from "./pages/History.jsx";
import Practice from "./pages/Practice.jsx";

export default function App() {
  const [user, setUser] = useState(getUser());
  const navigate = useNavigate();

  function logout() {
    clearAuth();
    setUser(null);
    navigate("/login");
  }

  return (
    <>
      {user && (
        <header className="navbar">
          <div className="nav-left">
            <strong>AI Interview Analyzer</strong>
            <nav className="nav-links">
              <NavLink to="/" end>Practice</NavLink>
              <NavLink to="/history">History</NavLink>
            </nav>
          </div>
          <div className="nav-right">
            <span className="muted">Hi, {user.name}</span>
            <button className="btn small secondary" onClick={logout}>
              Log out
            </button>
          </div>
        </header>
      )}
      <main className="container">
        <Routes>
          <Route path="/login" element={user ? <Navigate to="/" /> : <AuthPage onAuth={setUser} />} />
          <Route path="/" element={user ? <Practice /> : <Navigate to="/login" />} />
          <Route path="/history" element={user ? <History /> : <Navigate to="/login" />} />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </main>
    </>
  );
}
