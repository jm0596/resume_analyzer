import { useEffect, useId, useRef, useState } from "react";

const ACCEPTED_EXTENSIONS = [".pdf", ".md"];
const MAX_RESUME_BYTES = 5 * 1024 * 1024;
const TAPE_NUMBERS = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100];
// Matches the backend's score labels: Weak <50, Moderate 50–74, Strong 75+.
const FIT_RANGES = [
  { name: "Weak", from: 0, to: 50 },
  { name: "Moderate", from: 50, to: 75 },
  { name: "Strong", from: 75, to: 100 },
];

// Returns a user-facing message if the form can't be submitted, otherwise "".
function validate(resume, jobDescription) {
  if (!resume) {
    return "Choose a resume file (.pdf or .md).";
  }
  const name = resume.name.toLowerCase();
  if (!ACCEPTED_EXTENSIONS.some((extension) => name.endsWith(extension))) {
    return "Unsupported file type. Upload a .pdf or .md resume.";
  }
  if (resume.size > MAX_RESUME_BYTES) {
    return "Resume file is too large. The limit is 5 MB.";
  }
  if (!jobDescription.trim()) {
    return "Paste the job description.";
  }
  return "";
}

// FastAPI returns `detail` as a string for our errors, or a list for validation errors.
function errorMessage(body, status) {
  if (typeof body.detail === "string") {
    return body.detail;
  }
  return `Request failed with status ${status}`;
}

function formatSize(bytes) {
  return bytes < 1024 * 1024
    ? `${Math.max(1, Math.round(bytes / 1024))} KB`
    : `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function ResumePicker({ file, onChange }) {
  const inputId = useId();
  const [dragging, setDragging] = useState(false);

  function handleDrop(event) {
    event.preventDefault();
    setDragging(false);
    const dropped = event.dataTransfer.files[0];
    if (dropped) {
      onChange(dropped);
    }
  }

  return (
    <div className="field">
      <label className="field-label" htmlFor={inputId}>
        Resume
      </label>
      <label
        htmlFor={inputId}
        className={`dropzone${dragging ? " is-dragging" : ""}${file ? " has-file" : ""}`}
        onDragOver={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
      >
        <input
          id={inputId}
          className="visually-hidden"
          type="file"
          accept={ACCEPTED_EXTENSIONS.join(",")}
          onChange={(event) => onChange(event.target.files[0] ?? null)}
        />
        {file ? (
          <>
            <span className="dropzone-file">{file.name}</span>
            <span className="dropzone-hint">
              {formatSize(file.size)}. Click or drop another file to replace it.
            </span>
          </>
        ) : (
          <>
            <span className="dropzone-title">Drop your resume here or click to choose</span>
            <span className="dropzone-hint">PDF or Markdown, up to 5 MB</span>
          </>
        )}
      </label>
    </div>
  );
}

function FitTape({ score, label }) {
  return (
    <div
      className="tape-wrap"
      role="meter"
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={score}
      aria-valuetext={`${score} out of 100, ${label}`}
      aria-label="Fit score"
    >
      <div className="tape-area" aria-hidden="true">
        <div className="tape-marker" style={{ left: `${score}%` }}>
          <span className="tape-score">{score}</span>
        </div>
        <div className="tape">
          {TAPE_NUMBERS.map((number) => (
            <span
              key={number}
              // The needle would cover numbers next to the score, which is shown above anyway.
              className={`tape-number${Math.abs(number - score) < 4 ? " is-covered" : ""}`}
              style={{ left: `${number}%` }}
            >
              {number}
            </span>
          ))}
        </div>
      </div>
      <div className="tape-ranges" aria-hidden="true">
        {FIT_RANGES.map((range) => (
          <span
            key={range.name}
            className={`tape-range${label.startsWith(range.name) ? " is-current" : ""}`}
            style={{ width: `${range.to - range.from}%` }}
          >
            {range.name}
          </span>
        ))}
      </div>
    </div>
  );
}

// The backend's label ("Strong fit", "Moderate fit", "Weak fit") picks the color.
function toneOf(label) {
  return label.split(" ")[0].toLowerCase();
}

function formatDate(isoTimestamp) {
  return new Date(isoTimestamp).toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function Report({ report }) {
  const tone = toneOf(report.label);
  const reportRef = useRef(null);

  // The report appears below the form, so bring it into view when it arrives.
  useEffect(() => {
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    reportRef.current?.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth" });
  }, [report]);

  return (
    <section
      ref={reportRef}
      className="report"
      aria-labelledby="report-heading"
      aria-live="polite"
    >
      <h2 id="report-heading" className="visually-hidden">
        Fit report
      </h2>
      {report.resume_filename && (
        <p className="report-source">
          {report.resume_filename}, analyzed {formatDate(report.created_at)}
        </p>
      )}
      <FitTape score={report.score} label={report.label} />

      <div className="verdict">
        <p className={`verdict-label tone-${tone}`}>{report.label}</p>
        <p className="verdict-summary">{report.summary}</p>
      </div>

      <div className="findings">
        <section className="finding">
          <h3>Missing keywords</h3>
          {report.missing_keywords.length > 0 ? (
            <ul className="chips">
              {report.missing_keywords.map((keyword, index) => (
                <li key={index}>{keyword}</li>
              ))}
            </ul>
          ) : (
            <p className="finding-empty">Your resume covers the job's key terms.</p>
          )}
        </section>

        <FindingList
          title="Skill gaps"
          items={report.skill_gaps}
          emptyText="No skill gaps found."
        />
        <FindingList
          title="Phrasing suggestions"
          items={report.phrasing_suggestions}
          emptyText="No phrasing changes suggested."
          wide
        />
      </div>

      <p className="report-model">Analyzed by {report.model}</p>
      {report.id === null && (
        <p className="report-unsaved">
          This report couldn&rsquo;t be saved, so it won&rsquo;t appear in past analyses.
        </p>
      )}
    </section>
  );
}

function PastAnalyses({ analyses, loadError, openId, onOpen, onDelete }) {
  return (
    <section className="history" aria-labelledby="history-heading">
      <h2 id="history-heading">Past analyses</h2>
      {loadError && (
        <p className="history-error" role="alert">
          {loadError}
        </p>
      )}
      {analyses.length === 0 && !loadError ? (
        <p className="history-empty">Your analyses will be listed here after you run one.</p>
      ) : (
        <ul className="history-list">
          {analyses.map((item) => (
            <li key={item.id} className={item.id === openId ? "is-open" : undefined}>
              <button
                type="button"
                className="history-open"
                aria-current={item.id === openId ? "true" : undefined}
                onClick={() => onOpen(item.id)}
              >
                <span className={`history-score tone-${toneOf(item.label)}`}>
                  {item.score}
                  <span className="visually-hidden">, {item.label}</span>
                </span>
                <span className="history-text">
                  <span className="history-file">{item.resume_filename}</span>
                  <span className="history-job">{item.job_snippet}</span>
                </span>
                <time className="history-date" dateTime={item.created_at}>
                  {formatDate(item.created_at)}
                </time>
              </button>
              <button
                type="button"
                className="history-delete"
                onClick={() => onDelete(item)}
                aria-label={`Delete the analysis of ${item.resume_filename} from ${formatDate(item.created_at)}`}
              >
                Delete
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

function FindingList({ title, items, emptyText, wide = false }) {
  return (
    <section className={`finding${wide ? " finding-wide" : ""}`}>
      <h3>{title}</h3>
      {items.length > 0 ? (
        <ul className="finding-list">
          {items.map((item, index) => (
            <li key={index}>{item}</li>
          ))}
        </ul>
      ) : (
        <p className="finding-empty">{emptyText}</p>
      )}
    </section>
  );
}

export default function App() {
  const jobDescriptionId = useId();
  const [resume, setResume] = useState(null);
  const [jobDescription, setJobDescription] = useState("");
  const [status, setStatus] = useState("idle"); // idle | loading | success | error
  const [report, setReport] = useState(null);
  const [error, setError] = useState("");
  const [analyses, setAnalyses] = useState([]);
  const [historyError, setHistoryError] = useState("");

  async function loadAnalyses() {
    try {
      const response = await fetch("/api/analyses");
      if (!response.ok) {
        throw new Error();
      }
      setAnalyses(await response.json());
      setHistoryError("");
    } catch {
      setHistoryError("Past analyses couldn't be loaded. Check that the backend is running.");
    }
  }

  useEffect(() => {
    loadAnalyses();
  }, []);

  async function openAnalysis(id) {
    try {
      const response = await fetch(`/api/analyses/${id}`);
      const body = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(errorMessage(body, response.status));
      }
      setReport(body);
      setStatus("success");
      setHistoryError("");
    } catch (requestError) {
      setHistoryError(`That analysis couldn't be opened. ${requestError.message}`);
    }
  }

  async function deleteAnalysis(item) {
    if (!window.confirm(`Delete the analysis of ${item.resume_filename}? This can't be undone.`)) {
      return;
    }
    try {
      const response = await fetch(`/api/analyses/${item.id}`, { method: "DELETE" });
      if (!response.ok && response.status !== 404) {
        const body = await response.json().catch(() => ({}));
        throw new Error(errorMessage(body, response.status));
      }
      if (report?.id === item.id) {
        setReport(null);
        setStatus("idle");
      }
      await loadAnalyses();
    } catch (requestError) {
      setHistoryError(`That analysis couldn't be deleted. ${requestError.message}`);
    }
  }

  // Editing the form clears an old error so it doesn't describe stale input.
  function clearError() {
    if (status === "error") {
      setStatus("idle");
    }
  }

  async function analyze(event) {
    event.preventDefault();
    setReport(null);

    const validationError = validate(resume, jobDescription);
    if (validationError) {
      setError(validationError);
      setStatus("error");
      return;
    }

    setStatus("loading");
    setError("");
    const formData = new FormData();
    formData.append("resume", resume);
    formData.append("job_description", jobDescription);

    try {
      const response = await fetch("/api/analyze", { method: "POST", body: formData });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(errorMessage(body, response.status));
      }
      setReport(body);
      setStatus("success");
      loadAnalyses();
    } catch (requestError) {
      setError(requestError.message);
      setStatus("error");
    }
  }

  const loading = status === "loading";

  return (
    <main className="page">
      <header className="masthead">
        <p className="wordmark">Resume Analyzer</p>
        <h1>How well does your resume fit the job?</h1>
        <p className="lede">
          Add your resume and the job description. You&rsquo;ll get a fit score out of 100 and
          specific changes to make.
        </p>
      </header>

      <form className="inputs" onSubmit={analyze} aria-busy={loading}>
        <ResumePicker
          file={resume}
          onChange={(file) => {
            setResume(file);
            clearError();
          }}
        />

        <div className="field">
          <label className="field-label" htmlFor={jobDescriptionId}>
            Job description
          </label>
          <textarea
            id={jobDescriptionId}
            rows={9}
            placeholder="Paste the full job posting"
            value={jobDescription}
            onChange={(event) => {
              setJobDescription(event.target.value);
              clearError();
            }}
          />
        </div>

        <div className="actions">
          <button type="submit" disabled={loading}>
            {loading ? "Analyzing…" : "Analyze resume"}
          </button>
          <p className="privacy-note">
            Your resume is sent to Google Gemini for the analysis. The resume and its report
            are saved in past analyses, where you can delete them.
          </p>
        </div>
      </form>

      {loading && (
        <p className="status-note" role="status">
          Comparing your resume with the job description. This usually takes a few seconds.
        </p>
      )}

      {status === "error" && (
        <div className="error" role="alert">
          <p className="error-title">The resume couldn&rsquo;t be analyzed</p>
          <p>{error}</p>
        </div>
      )}

      {status === "success" && report && <Report report={report} />}

      <PastAnalyses
        analyses={analyses}
        loadError={historyError}
        openId={status === "success" ? report?.id : null}
        onOpen={openAnalysis}
        onDelete={deleteAnalysis}
      />
    </main>
  );
}
