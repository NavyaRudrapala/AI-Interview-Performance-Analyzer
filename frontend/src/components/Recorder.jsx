import { useEffect, useRef, useState } from "react";

const extensionFor = (type) => (type.includes("mp4") ? ".mp4" : type.includes("ogg") ? ".ogg" : ".webm");
const fmt = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;

// Records from the microphone OR accepts an uploaded audio file.
// Calls onAudio(blob, filename) when an answer is ready.
export default function Recorder({ onAudio, disabled }) {
  const [recording, setRecording] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [error, setError] = useState("");
  const recorderRef = useRef(null);
  const chunksRef = useRef([]);
  const timerRef = useRef(null);
  const streamRef = useRef(null);

  // Stop the microphone if the user leaves the page mid-recording
  useEffect(() => {
    return () => {
      clearInterval(timerRef.current);
      if (streamRef.current) streamRef.current.getTracks().forEach((t) => t.stop());
    };
  }, []);

  async function start() {
    setError("");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;
      const recorder = new MediaRecorder(stream);
      chunksRef.current = [];
      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };
      recorder.onstop = () => {
        const type = recorder.mimeType || "audio/webm";
        const blob = new Blob(chunksRef.current, { type });
        setPreviewUrl(URL.createObjectURL(blob));
        onAudio(blob, "answer" + extensionFor(type));
        stream.getTracks().forEach((t) => t.stop());
      };
      recorder.start();
      recorderRef.current = recorder;
      setSeconds(0);
      setRecording(true);
      timerRef.current = setInterval(() => setSeconds((s) => s + 1), 1000);
    } catch {
      setError("Microphone access was blocked or not found. Allow it in your browser, or upload an audio file instead.");
    }
  }

  function stop() {
    clearInterval(timerRef.current);
    setRecording(false);
    if (recorderRef.current) recorderRef.current.stop();
  }

  function onFile(e) {
    const file = e.target.files[0];
    if (!file) return;
    setPreviewUrl(URL.createObjectURL(file));
    onAudio(file, file.name);
  }

  return (
    <div className="recorder">
      <div className="row">
        {!recording ? (
          <button className="btn" onClick={start} disabled={disabled}>
            ● Start recording
          </button>
        ) : (
          <button className="btn danger" onClick={stop}>
            ■ Stop ({fmt(seconds)})
          </button>
        )}
        <span className="muted">or</span>
        <label className="btn secondary file-btn">
          Upload audio file
          <input type="file" accept="audio/*,.m4a,.mp3,.wav,.webm,.ogg,.flac,.mp4" onChange={onFile} disabled={disabled || recording} hidden />
        </label>
      </div>
      {error && <div className="error">{error}</div>}
      {previewUrl && !recording && (
        <div className="preview">
          <p className="muted">Listen to your answer before submitting:</p>
          <audio src={previewUrl} controls />
        </div>
      )}
    </div>
  );
}
