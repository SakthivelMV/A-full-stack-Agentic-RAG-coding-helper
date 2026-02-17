
"use client";
import { useState } from "react";
import { askBackend } from "../lib/api";
import "../styles/global.css";

type LangType = "auto" | "python" | "javascript" | "java";

export default function Home() {
  const [q, setQ] = useState("");
  const [lang, setLang] = useState<LangType>("auto");
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const onAsk = async () => {
    setLoading(true);
    setError(null);
    setData(null);
    try {
      const res = await askBackend(q, 8, lang);
      setData(res);
    } catch (e: any) {
      setError(e?.message || "Request failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="container">
      {/* Header */}
      <header className="glass-header">
        <div className="brand">
          <div className="logo-dot" />
          <div className="title-wrap">
            <h1 className="title">Agentic RAG Coding Helper</h1>
            <p className="subtitle">Ollama Embeddings • MiniLM • Next JS  </p>
          </div>
        </div>

        {/* Status chip removed (no health check) */}
        <div className="status-chip" data-status="ok">
          <span className="status-dot" />
          <span>Ready</span>
        </div>
      </header>

      {/* Query card */}
      <section className="card query-card">
        <div className="row">
          <label className="label">Language</label>
          <select
            value={lang}
            onChange={(e) => setLang(e.target.value as LangType)}
            className="input select"
            aria-label="Language selector"
          >
            {["auto", "python", "javascript", "java"].map((l) => (
              <option key={l} value={l}>
                {l}
              </option>
            ))}
          </select>
          <span className="hint">Auto selects or manual</span>
        </div>

        <div className="row">
          <textarea
            className="input textarea"
            placeholder="Ask about Python/JS/Java manuals…"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            maxLength={2000}
            rows={4}
          />
        </div>

        <div className="row footer-row">
          <div className="muted">Characters: {q.length}/2000</div>
          <button className="btn-primary" onClick={onAsk} disabled={loading || !q.trim()}>
            {loading ? (
              <span className="spinner">
                <span className="spin-dot" />
                Working…
              </span>
            ) : (
              "Ask"
            )}
          </button>
        </div>
      </section>

      {/* Error toast */}
      {error && (
        <div className="toast toast-error" role="alert" aria-live="assertive">
          <div className="toast-dot" />
          <div className="toast-text">{error}</div>
          <button className="toast-close" onClick={() => setError(null)} aria-label="Close">
            ×
          </button>
        </div>
      )}

      {/* Answer panel */}
      {data && (
        <section className="card answer-card">
          <div className="answer-header">
            <h2 className="answer-title">Answer</h2>
            <span className={`cache-badge ${data.cached ? "cached" : "fresh"}`}>
              {data.cached ? "Served from cache" : "Fresh result"}
            </span>
          </div>

          <article className="answer-content">{formatAnswer(data.answer)}</article>

          <div className="divider" />

          <h3 className="sources-title">Top sources</h3>
          <ul className="sources-list">
            {data.sources.map((s: any, i: number) => (
              <li key={i} className="source-item">
                <div className="source-icon">📄</div>
                <div className="source-info">
                  <div className="source-title">
                    <strong>{s.title}</strong>
                    <span className="source-lang">{s.language}</span>
                  </div>
                  <code className="source-path">{s.source_path}</code>
                  <div className="source-scores">
                    {typeof s.rerank_score === "number" && (
                      <span className="score-pill">rerank: {s.rerank_score.toFixed(3)}</span>
                    )}
                    {typeof s.score === "number" && (
                      <span className="score-pill muted">sim: {s.score.toFixed(3)}</span>
                    )}
                  </div>
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}
    </main>
  );
}

/** Minimal code/prose formatter. Swap for remark/rehype later if needed. */
function formatAnswer(answer: string) {
  const chunks = answer.split(/```/);
  return (
    <>
      {chunks.map((chunk, idx) => {
        if (idx % 2 === 1) {
          const lines = chunk.split("\n");
          const lang = lines[0].trim().match(/^[a-zA-Z]+$/) ? lines[0].trim() : "plaintext";
          const code = lang === "plaintext" ? chunk : lines.slice(1).join("\n");
          return (
            <pre className={`code-block lang-${lang}`} key={idx}>
              <code>{code}</code>
            </pre>
          );
        }
        return (
          <p className="answer-paragraph" key={idx}>
            {chunk}
          </p>
        );
      })}
    </>
  );
}
