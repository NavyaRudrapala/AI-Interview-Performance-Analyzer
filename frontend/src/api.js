// All communication with the FastAPI backend goes through this file.
const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export const getToken = () => localStorage.getItem("token");

export function getUser() {
  try {
    return JSON.parse(localStorage.getItem("user"));
  } catch {
    return null;
  }
}

export function saveAuth({ token, user }) {
  localStorage.setItem("token", token);
  localStorage.setItem("user", JSON.stringify(user));
}

export function clearAuth() {
  localStorage.removeItem("token");
  localStorage.removeItem("user");
}

async function request(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  let res;
  try {
    res = await fetch(API + path, { ...options, headers });
  } catch {
    throw new Error("Cannot reach the server. Is the backend running on port 8000?");
  }

  let data = null;
  try {
    data = await res.json();
  } catch {
    /* no JSON body */
  }

  if (!res.ok) {
    // Expired or invalid token on a protected route: send the user back to login
    if (res.status === 401 && token && !path.startsWith("/api/auth/")) {
      clearAuth();
      window.location.href = "/login";
    }
    const d = data && data.detail;
    const message =
      typeof d === "string"
        ? d
        : d && d.message
        ? d.message
        : Array.isArray(d)
        ? d.map((x) => x.msg).join(", ")
        : "Something went wrong. Please try again.";
    throw new Error(message);
  }
  return data;
}

const json = (body) => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export const api = {
  login: (email, password) => request("/api/auth/login", json({ email, password })),
  register: (name, email, password) => request("/api/auth/register", json({ name, email, password })),
  questions: () => request("/api/questions"),
  // Sends the question id + audio as multipart form data (matches POST /api/sessions)
  submitSession: (questionId, audioBlob, filename) => {
    const form = new FormData();
    form.append("question_id", questionId);
    form.append("audio", audioBlob, filename);
    return request("/api/sessions", { method: "POST", body: form });
  },
  sessions: () => request("/api/sessions"),
  session: (id) => request(`/api/sessions/${id}`),
  deleteSession: (id) => request(`/api/sessions/${id}`, { method: "DELETE" }),
};
