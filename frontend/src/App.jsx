import { useMemo, useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const DEMO = Array.from({ length: 187 }, (_, i) =>
  Number((0.18 * Math.sin(i * 0.18) + 0.06 * Math.sin(i * 0.73)).toFixed(5))
);

function Waveform({ values }) {
  const points = useMemo(() => {
    if (!values.length) return "";
    const min = Math.min(...values), max = Math.max(...values);
    const span = max - min || 1;
    return values.map((v, i) => {
      const x = (i / Math.max(1, values.length - 1)) * 760;
      const y = 100 - ((v - min) / span) * 180;
      return `${x},${y}`;
    }).join(" ");
  }, [values]);
  return <div className="wave"><svg viewBox="0 0 760 120" role="img" aria-label="ECG input waveform">
    <line x1="0" y1="60" x2="760" y2="60" className="baseline" />
    {points && <polyline points={points} className="trace" />}
  </svg></div>;
}

export default function App() {
  const [raw, setRaw] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const samples = useMemo(() => {
    try {
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) && parsed.length === 187 && parsed.every(Number.isFinite) ? parsed : [];
    } catch { return []; }
  }, [raw]);

  function loadDemo() {
    setRaw(JSON.stringify(DEMO));
    setResult(null); setError("");
  }

  async function analyse() {
    setError(""); setResult(null);
    if (!samples.length) {
      setError("Paste a JSON array containing exactly 187 finite numeric samples.");
      return;
    }
    setLoading(true);
    try {
      const response = await fetch(`${API}/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ samples, model: "random_forest" })
      });
      const body = await response.json();
      if (!response.ok) throw new Error(body.detail || "API request failed");
      setResult(body);
    } catch (e) {
      setError(`${e.message}. Ensure the FastAPI server is running and a trained model is available.`);
    } finally { setLoading(false); }
  }

  return <main className="shell">
    <header className="topbar">
      <a className="brand" href="#"><span className="brandmark">N</span><span>NALAORA<span className="muted">-ECG</span><small>AI-ASSISTED ECG RESEARCH</small></span></a>
      <span className="status"><i /> RESEARCH PROTOTYPE</span>
    </header>
    <section className="hero">
      <div className="eyebrow">CARDIAC SIGNAL INTELLIGENCE / 01</div>
      <h1>Understand the signal.<br /><em>Explore the rhythm.</em></h1>
      <p>An experimental ECG heartbeat classification interface powered by machine learning and signal feature engineering.</p>
    </section>
    <section className="grid">
      <article className="panel input-panel">
        <div className="panel-head"><div><span className="number">01</span><h2>ECG input</h2></div><span className="tag">187 SAMPLES</span></div>
        <p className="helper">Provide one preprocessed heartbeat as a JSON array of 187 numeric samples.</p>
        <textarea value={raw} onChange={e => setRaw(e.target.value)} placeholder="[0.12, 0.14, 0.18, ...]" spellCheck="false" />
        <div className="input-meta"><span>{samples.length ? "187 / 187 valid samples" : "Awaiting valid input"}</span><button className="text-button" onClick={loadDemo}>Load demo signal</button></div>
        <Waveform values={samples.length ? samples : DEMO} />
        <button className="primary" onClick={analyse} disabled={loading}>{loading ? "ANALYSING..." : "ANALYSE ECG"} <span>↗</span></button>
        {error && <div className="error">{error}</div>}
      </article>
      <article className="panel result-panel">
        <div className="panel-head"><div><span className="number">02</span><h2>Model output</h2></div><span className="tag">EXPERIMENTAL</span></div>
        {!result ? <div className="empty"><div className="pulse">⌁</div><h3>Awaiting analysis</h3><p>Submit a valid 187-sample ECG beat to view the model's predicted class and class scores.</p></div> :
          <div className="output">
            <div className="result-label">PREDICTED CLASS</div>
            <div className="prediction">{result.predicted_class}</div>
            <div className="result-label">CLASS PROBABILITIES</div>
            {Object.entries(result.probabilities).sort((a,b) => b[1]-a[1]).map(([name, score]) =>
              <div className="prob" key={name}><div><b>{name}</b><span>{(score*100).toFixed(1)}%</span></div><div className="track"><i style={{width: `${score*100}%`}} /></div></div>
            )}
            <p className="model-name">MODEL · {result.model.replaceAll("_", " ").toUpperCase()}</p>
          </div>}
        <div className="notice"><b>Important safety note</b><p>Research prototype only. This output is not a diagnosis, clinical triage, emergency assessment, or treatment recommendation. Do not use it to make healthcare decisions.</p></div>
      </article>
    </section>
    <footer><span>NALAORA-ECG · ACADEMIC AI/ML PROJECT</span><span>BUILT FOR RESEARCH & LEARNING</span></footer>
  </main>;
}
