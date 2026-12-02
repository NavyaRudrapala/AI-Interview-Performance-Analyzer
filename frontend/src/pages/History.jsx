import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../api.js";
import Results from "../components/Results.jsx";
import "./history.css";

const average = (nums) => (nums.length ? Math.round((nums.reduce((a, b) => a + b, 0) / nums.length) * 10) / 10 : 0);
const formatDate = (iso) =>
  new Date(iso).toLocaleString(undefined, { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });

export default function History() {
  const [sessions, setSessions] = useState([]); // newest first (as sent by the backend)
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [openId, setOpenId] = useState(null);

  useEffect(() => {
    api
      .sessions()
      .then((data) => setSessions(data.filter((s) => s.report)))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  async function remove(id) {
    if (!window.confirm("Delete this practice session permanently?")) return;
    try {
      await api.deleteSession(id);
      setSessions((list) => list.filter((s) => s.id !== id));
      if (openId === id) setOpenId(null);
    } catch (e) {
      setError(e.message);
    }
  }

  if (loading) return <p className="muted">Loading your history...</p>;

  if (sessions.length === 0) {
    return (
      <>
        <h1>Practice history</h1>
        {error && <div className="error">{error}</div>}
        <div className="card">
          <p>You have not practiced yet.</p>
          <Link className="btn" to="/">Start your first practice</Link>
        </div>
      </>
    );
  }

  // Chart needs oldest -> newest
  const chartData = [...sessions].reverse().map((s, i) => ({
    attempt: `#${i + 1}`,
    Relevance: s.report.relevance_score,
    "Keyword coverage": s.report.keyword_coverage.coverage,
  }));

  return (
    <>
      <h1>Practice history</h1>
      {error && <div className="error">{error}</div>}

      <div className="stats">
        <div className="card">
          <div className="big">{sessions.length}</div>
          <div className="muted">Attempts</div>
        </div>
        <div className="card">
          <div className="big">{average(sessions.map((s) => s.report.relevance_score))}%</div>
          <div className="muted">Avg. relevance</div>
        </div>
        <div className="card">
          <div className="big">{average(sessions.map((s) => s.report.keyword_coverage.coverage))}%</div>
          <div className="muted">Avg. keyword coverage</div>
        </div>
        <div className="card">
          <div className="big">{average(sessions.map((s) => s.report.words_per_minute))}</div>
          <div className="muted">Avg. WPM</div>
        </div>
        <div className="card">
          <div className="big">{average(sessions.map((s) => s.report.filler_words.total))}</div>
          <div className="muted">Avg. fillers per answer</div>
        </div>
      </div>

      <div className="card">
        <h2>Progress over time</h2>
        {chartData.length < 2 ? (
          <p className="muted">Complete at least two attempts to see your progress chart.</p>
        ) : (
          <div className="chart-box">
            <ResponsiveContainer>
              <LineChart data={chartData} margin={{ top: 5, right: 15, left: -10, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="attempt" />
                <YAxis domain={[0, 100]} />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="Relevance" stroke="#0e7c7b" strokeWidth={2} />
                <Line type="monotone" dataKey="Keyword coverage" stroke="#f4a300" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      <h2>All sessions</h2>
      {sessions.map((s) => (
        <div className="card" key={s.id}>
          <div className="session-row">
            <div className="session-info">
              <strong>{s.question.text}</strong>
              <div className="muted small-text">
                {s.question.category} · {formatDate(s.created_at)}
              </div>
              <div className="session-metrics">
                <span className="chip">Relevance {s.report.relevance_score}%</span>
                <span className="chip">Coverage {s.report.keyword_coverage.coverage}%</span>
                <span className="chip">{s.report.words_per_minute} WPM</span>
                <span className="chip">{s.report.filler_words.total} fillers</span>
                <span className="chip">{s.report.pauses.count} pauses</span>
              </div>
            </div>
            <div className="session-actions">
              <button className="btn small secondary" onClick={() => setOpenId(openId === s.id ? null : s.id)}>
                {openId === s.id ? "Hide report" : "View report"}
              </button>
              <button className="btn small danger" onClick={() => remove(s.id)}>Delete</button>
            </div>
          </div>
          {openId === s.id && (
            <div className="session-detail">
              <Results session={s} />
            </div>
          )}
        </div>
      ))}
    </>
  );
}