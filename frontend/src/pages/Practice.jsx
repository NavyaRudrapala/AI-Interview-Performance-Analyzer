import { useEffect, useState } from "react";
import { api } from "../api.js";
import Recorder from "../components/Recorder.jsx";
import Results from "../components/Results.jsx";

export default function Practice() {
  const [questions, setQuestions] = useState([]);
  const [category, setCategory] = useState("All");
  const [selected, setSelected] = useState(null);
  const [audio, setAudio] = useState(null); // { blob, filename }
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  useEffect(() => {
    api.questions().then(setQuestions).catch((e) => setError(e.message));
  }, []);

  const categories = ["All", ...new Set(questions.map((q) => q.category))];
  const visible = category === "All" ? questions : questions.filter((q) => q.category === category);

  async function submit() {
    setError("");
    setResult(null);
    setBusy(true);
    try {
      const session = await api.submitSession(selected.id, audio.blob, audio.filename);
      setResult(session);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  function startOver() {
    setResult(null);
    setAudio(null);
    setSelected(null);
  }

  if (result) {
    return (
      <>
        <Results session={result} />
        <button className="btn" onClick={startOver}>Practice another question</button>
      </>
    );
  }

  return (
    <>
      <h1>Practice an interview question</h1>

      <section className="card">
        <h2>1. Choose a question</h2>
        <div className="chips">
          {categories.map((c) => (
            <button key={c} className={`chip clickable ${c === category ? "active" : ""}`} onClick={() => setCategory(c)}>
              {c}
            </button>
          ))}
        </div>
        <div className="question-list">
          {visible.map((q) => (
            <button key={q.id} className={`question ${selected && selected.id === q.id ? "active" : ""}`} onClick={() => setSelected(q)}>
              <span>{q.text}</span>
              <span className="muted small-text">{q.category}</span>
            </button>
          ))}
        </div>
      </section>

      <section className="card">
        <h2>2. Record or upload your answer</h2>
        {selected ? <p>Answering: <strong>{selected.text}</strong></p> : <p className="muted">Select a question first.</p>}
        <Recorder disabled={!selected || busy} onAudio={(blob, filename) => setAudio({ blob, filename })} />
      </section>

      <section className="card">
        <h2>3. Get your feedback</h2>
        {error && <div className="error">{error}</div>}
        {busy && <p className="muted">Transcribing and analyzing your answer. This can take up to a minute, please wait...</p>}
        <button className="btn" onClick={submit} disabled={!selected || !audio || busy}>
          {busy ? "Analyzing..." : "Submit answer"}
        </button>
      </section>
    </>
  );
}
