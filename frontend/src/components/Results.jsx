// Displays one analysis result. `session` has the same shape as the
// response of POST /api/sessions and GET /api/sessions/{id}.
const RING_RADIUS = 52;
const RING_LENGTH = 2 * Math.PI * RING_RADIUS;

function Ring({ value, label, children }) {
  const pct = Math.max(0, Math.min(100, value));
  const style = { "--circ": RING_LENGTH, "--offset": RING_LENGTH * (1 - pct / 100) };
  return (
    <div className="ring-card">
      <svg className="ring" viewBox="0 0 120 120" role="img" aria-label={`${label}: ${pct} percent`}>
        <circle className="ring-track" cx="60" cy="60" r={RING_RADIUS} />
        <circle className="ring-value" cx="60" cy="60" r={RING_RADIUS} style={style} />
        <text className="ring-text" x="60" y="68" textAnchor="middle">{Math.round(pct)}%</text>
      </svg>
      <div>
        <h3>{label}</h3>
        {children}
      </div>
    </div>
  );
}

// Shows where the speaking speed sits against the suggested 120-160 WPM range
function PaceMeter({ wpm }) {
  const MAX = 240;
  return (
    <div className="pace" aria-hidden="true">
      <div className="pace-band" style={{ left: `${(120 / MAX) * 100}%`, width: `${(40 / MAX) * 100}%` }} />
      <div className="pace-dot" style={{ left: `${Math.min(100, (wpm / MAX) * 100)}%` }} />
    </div>
  );
}

export default function Results({ session }) {
  const r = session.report;
  if (!r) return null;
  const kw = r.keyword_coverage;
  const fillers = Object.entries(r.filler_words.breakdown);

  return (
    <div className="results">
      <div className="results-head">
        <h2>Your feedback report</h2>
        <p className="muted">{session.question.text} ({session.duration}s recording)</p>
      </div>

      <div className="ring-row">
        <Ring value={r.relevance_score} label="Answer relevance">
          <p className="muted small-text">
            How close your answer is in meaning to the question. It does not prove the answer is correct.
          </p>
        </Ring>
        <Ring value={kw.coverage} label="Keyword coverage">
          <div className="chips">
            {kw.found.map((k) => (
              <span key={k} className="chip good">✓ {k}</span>
            ))}
            {kw.missing.map((k) => (
              <span key={k} className="chip bad">✗ {k}</span>
            ))}
          </div>
        </Ring>
      </div>

      <div className="tile-row">
        <div className="tile">
          <h3>Speaking speed</h3>
          <div className="big">{r.words_per_minute} <span className="unit">words/min</span></div>
          <PaceMeter wpm={r.words_per_minute} />
          <p className="muted small-text">Suggested range: 120 to 160 words per minute.</p>
        </div>
        <div className="tile">
          <h3>Filler words</h3>
          <div className="big">{r.filler_words.total}</div>
          <div className="chips">
            {fillers.length === 0 && <span className="muted small-text">None detected</span>}
            {fillers.map(([word, n]) => (
              <span key={word} className="chip">"{word}" × {n}</span>
            ))}
          </div>
        </div>
        <div className="tile">
          <h3>Pauses</h3>
          <div className="big">{r.pauses.count}</div>
          <p className="muted small-text">Gaps of 1 second or more. Total {r.pauses.total_seconds}s.</p>
          {r.pauses.pauses.map((p, i) => (
            <p key={i} className="small-text">{p.duration}s after "{p.after_word}" (at {p.start}s)</p>
          ))}
        </div>
      </div>

      <div className="card">
        <h2>Suggestions</h2>
        <ul className="tips">
          {r.feedback.map((tip, i) => (
            <li key={i}>{tip}</li>
          ))}
        </ul>
      </div>

      <div className="card">
        <h2>Transcript</h2>
        <p className="transcript">{session.transcript}</p>
      </div>
    </div>
  );
}
