import { useEffect, useState } from "react";
import {
  checkHealth,
  checkOllama,
  rankCandidates,
  type CandidateResult,
  type RankResponse,
} from "./api";
import "./App.css";

function ScoreBar({ label, value }: { label: string; value: number }) {
  return (
    <div className="score-row">
      <span>{label}</span>
      <div className="score-track">
        <div className="score-fill" style={{ width: `${Math.min(value, 100)}%` }} />
      </div>
      <strong>{value}</strong>
    </div>
  );
}

function CandidateCard({ data }: { data: CandidateResult }) {
  const tech = (data.skills.technical_skills as string[]) || [];
  const soft = (data.skills.soft_skills as string[]) || [];
  const techQ = (data.interview_questions.technical_questions as string[]) || [];
  const behavioral =
    (data.interview_questions.behavioral_questions as string[]) || [];

  return (
    <article className="candidate-card">
      <header>
        <h3>{String(data.profile.name || data.candidate)}</h3>
        <span
          className={`badge badge-${data.recommendation.replace(/\s+/g, "-").toLowerCase()}`}
        >
          {data.recommendation}
        </span>
      </header>

      <p className="summary">
        {String(data.profile.summary || "No summary extracted.")}
      </p>

      <div className="scores-grid">
        <ScoreBar
          label="Technical"
          value={Number(data.scoring.technical_score) || 0}
        />
        <ScoreBar
          label="Experience"
          value={Number(data.scoring.experience_score) || 0}
        />
        <ScoreBar
          label="Relevance"
          value={Number(data.scoring.relevance_score) || 0}
        />
        <ScoreBar label="Overall" value={data.overall_score} />
      </div>

      {tech.length > 0 && (
        <section>
          <h4>Technical skills</h4>
          <div className="chips">
            {tech.map((skill) => (
              <span key={skill} className="chip">
                {skill}
              </span>
            ))}
          </div>
        </section>
      )}

      {soft.length > 0 && (
        <section>
          <h4>Soft skills</h4>
          <div className="chips">
            {soft.map((skill) => (
              <span key={skill} className="chip chip-soft">
                {skill}
              </span>
            ))}
          </div>
        </section>
      )}

      {techQ.length > 0 && (
        <section>
          <h4>Interview questions</h4>
          <ul>
            {techQ.slice(0, 3).map((q) => (
              <li key={q}>{q}</li>
            ))}
          </ul>
          {behavioral.length > 0 && (
            <ul className="behavioral">
              {behavioral.map((q) => (
                <li key={q}>{q}</li>
              ))}
            </ul>
          )}
        </section>
      )}

      {Boolean(data.scoring.rationale) && (
        <p className="rationale">
          <strong>Rationale:</strong> {String(data.scoring.rationale)}
        </p>
      )}
    </article>
  );
}

export default function App() {
  const [backendOk, setBackendOk] = useState<boolean | null>(null);
  const [ollamaMessage, setOllamaMessage] = useState<string | null>(null);
  const [jdFile, setJdFile] = useState<File | null>(null);
  const [resumeFiles, setResumeFiles] = useState<File[]>([]);
  const [ollamaOk, setOllamaOk] = useState(false);
  const [loading, setLoading] = useState(false);
  const [elapsed, setElapsed] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<RankResponse | null>(null);

  async function refreshStatus() {
    const health = await checkHealth();
    setBackendOk(health);
    const status = await checkOllama();
    setOllamaOk(status.ok);
    setOllamaMessage(
      status.ok
        ? `Ollama ready · model: ${status.model}`
        : status.message,
    );
  }

  useEffect(() => {
    refreshStatus();
  }, []);

  useEffect(() => {
    if (!loading) {
      setElapsed(0);
      return;
    }
    const timer = setInterval(() => setElapsed((s) => s + 1), 1000);
    return () => clearInterval(timer);
  }, [loading]);

  function addResumeFiles(fileList: FileList | null) {
    if (!fileList?.length) return;
    const pdfs = Array.from(fileList).filter(
      (f) =>
        f.type === "application/pdf" ||
        f.name.toLowerCase().endsWith(".pdf"),
    );
    if (pdfs.length === 0) {
      setError("Please choose PDF files only.");
      return;
    }
    setError(null);
    setResumeFiles((prev) => {
      const existing = new Set(prev.map((f) => `${f.name}-${f.size}`));
      const next = [...prev];
      for (const file of pdfs) {
        const key = `${file.name}-${file.size}`;
        if (!existing.has(key)) {
          existing.add(key);
          next.push(file);
        }
      }
      return next;
    });
  }

  function removeResume(index: number) {
    setResumeFiles((prev) => prev.filter((_, i) => i !== index));
  }

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setError(null);

    if (!jdFile) {
      setError("Upload a job description PDF.");
      return;
    }
    if (resumeFiles.length === 0) {
      setError("Upload at least one resume PDF.");
      return;
    }

    const ollama = await checkOllama();
    if (!ollama.ok) {
      setError(ollama.message);
      return;
    }

    setLoading(true);
    try {
      const data = await rankCandidates(jdFile, resumeFiles);
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Evaluation failed.");
    } finally {
      setLoading(false);
      await refreshStatus();
    }
  }

  const formatElapsed = (seconds: number) => {
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return m > 0 ? `${m}m ${s}s` : `${s}s`;
  };

  return (
    <div className="app">
      <header className="hero">
        <p className="eyebrow">CrewAI · Ollama · FastAPI</p>
        <h1>AI Hiring Platform</h1>
        <p className="subtitle">
          Multi-agent resume screening — analyze profiles, extract skills,
          generate interviews, and rank candidates automatically.
        </p>
        <div
          className={`status-pill ${backendOk ? "ok" : backendOk === false ? "bad" : ""}`}
        >
          {backendOk === null && "Checking backend…"}
          {backendOk === true && "Backend connected"}
          {backendOk === false && "Backend offline — start uvicorn on port 8001"}
        </div>
        {ollamaMessage && (
          <p className={`ollama-hint ${ollamaOk ? "ok" : "bad"}`}>{ollamaMessage}</p>
        )}
        <div className="setup-note">
          <strong>3 terminals:</strong> (1) Ollama <em>app</em> or <code>ollama serve</code>{" "}
          — do <strong>not</strong> use <code>ollama run mistral</code> while screening.
          (2) Backend on port <strong>8001</strong>. (3) Frontend <code>npm run dev</code>.
        </div>
      </header>

      <main className="layout">
        <form className="upload-panel" onSubmit={handleSubmit}>
          <h2>Run hiring pipeline</h2>

          <label className="field">
            <span>Job description (PDF)</span>
            <input
              type="file"
              accept="application/pdf,.pdf"
              onChange={(e) => setJdFile(e.target.files?.[0] ?? null)}
            />
            {jdFile && <p className="file-selected">Selected: {jdFile.name}</p>}
          </label>

          <div className="field">
            <span>Candidate resumes (PDF)</span>
            <input
              type="file"
              accept="application/pdf,.pdf"
              multiple
              onChange={(e) => addResumeFiles(e.target.files)}
            />
            <p className="file-hint">
              Choose one or many PDFs. Use Ctrl+click to select multiple at once.
            </p>
            {resumeFiles.length > 0 && (
              <ul className="resume-list">
                {resumeFiles.map((file, index) => (
                  <li key={`${file.name}-${file.size}-${index}`}>
                    <span>{file.name}</span>
                    <button
                      type="button"
                      className="remove-btn"
                      onClick={() => removeResume(index)}
                    >
                      Remove
                    </button>
                  </li>
                ))}
              </ul>
            )}
            <p className="file-hint">{resumeFiles.length} resume(s) ready</p>
          </div>

          {!ollamaOk && ollamaMessage && (
            <p className="warn">Ollama warning: {ollamaMessage}</p>
          )}

          <button
            type="submit"
            disabled={
              loading ||
              backendOk === false ||
              !jdFile ||
              resumeFiles.length === 0
            }
          >
            {loading ? `AI working… ${formatElapsed(elapsed)}` : "Evaluate & rank candidates"}
          </button>

          {error && <p className="error">{error}</p>}
        </form>

        <section className="results-panel">
          {!result && !loading && (
            <div className="empty-state">
              <h2>Results</h2>
              <p>
                Upload a JD and resumes to see structured scores and
                recommendations.
              </p>
            </div>
          )}

          {loading && (
            <div className="loading-state">
              <div className="spinner" />
              <p>
                Running CrewAI + Ollama ({formatElapsed(elapsed)}). First CV often
                takes <strong>3–15 minutes</strong> on CPU — watch the backend terminal.
                {resumeFiles.length} CV(s) queued.
              </p>
            </div>
          )}

          {result && (
            <>
              <h2>Ranking</h2>
              <ol className="ranking-list">
                {result.ranking.map((row) => (
                  <li key={row.candidate}>
                    <span className="rank">#{row.rank}</span>
                    <span className="name">{row.candidate}</span>
                    <span className="score">{row.overall_score}/100</span>
                    <span className="rec">{row.recommendation}</span>
                  </li>
                ))}
              </ol>

              <h2>Candidate details</h2>
              <div className="cards">
                {result.candidates.map((candidate) => (
                  <CandidateCard key={candidate.candidate} data={candidate} />
                ))}
              </div>
            </>
          )}
        </section>
      </main>
    </div>
  );
}
