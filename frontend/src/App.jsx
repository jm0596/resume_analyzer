import { useState } from "react";

const ACCEPTED_EXTENSIONS = [".pdf", ".md"];
const MAX_RESUME_BYTES = 5 * 1024 * 1024;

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

function RecommendationList({ title, items }) {
  return (
    <section className="recommendations">
      <h3>{title}</h3>
      {items.length > 0 ? (
        <ul>
          {items.map((item, index) => (
            <li key={index}>{item}</li>
          ))}
        </ul>
      ) : (
        <p className="empty">None found.</p>
      )}
    </section>
  );
}

function Report({ report }) {
  // The backend's label ("Strong fit", "Moderate fit", "Weak fit") picks the badge color.
  const tone = report.label.split(" ")[0].toLowerCase();
  return (
    <section className="result success" aria-live="polite">
      <p className="label">Fitment score</p>
      <p className={`score ${tone}`}>
        <span className="score-value">{report.score}</span>
        <span className="score-max">/100</span>
        <span className="score-label">{report.label}</span>
      </p>
      <p>{report.summary}</p>
      <RecommendationList title="Missing keywords" items={report.missing_keywords} />
      <RecommendationList title="Skill gaps" items={report.skill_gaps} />
      <RecommendationList title="Phrasing suggestions" items={report.phrasing_suggestions} />
      <p className="model">Analyzed by {report.model}</p>
    </section>
  );
}

export default function App() {
  const [resume, setResume] = useState(null);
  const [jobDescription, setJobDescription] = useState("");
  const [status, setStatus] = useState("idle"); // idle | loading | success | error
  const [report, setReport] = useState(null);
  const [error, setError] = useState("");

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
    } catch (requestError) {
      setError(requestError.message);
      setStatus("error");
    }
  }

  return (
    <main className="container">
      <h1>Resume Analyzer</h1>
      <p className="subtitle">See how well a resume fits a job description.</p>

      <form className="analyze-form" onSubmit={analyze}>
        <label htmlFor="resume">Resume (.pdf or .md, up to 5 MB)</label>
        <input
          id="resume"
          type="file"
          accept={ACCEPTED_EXTENSIONS.join(",")}
          onChange={(event) => setResume(event.target.files[0] ?? null)}
        />

        <label htmlFor="job-description">Job description</label>
        <textarea
          id="job-description"
          rows={10}
          placeholder="Paste the job description here"
          value={jobDescription}
          onChange={(event) => setJobDescription(event.target.value)}
        />

        <button type="submit" disabled={status === "loading"}>
          {status === "loading" ? "Analyzing…" : "Analyze"}
        </button>
      </form>

      {status === "success" && report && <Report report={report} />}

      {status === "error" && (
        <section className="result error" role="alert">
          <p className="label">Error</p>
          <p>{error}</p>
        </section>
      )}
    </main>
  );
}
