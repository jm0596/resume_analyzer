import { useState } from "react";

export default function App() {
  const [status, setStatus] = useState("idle"); // idle | loading | success | error
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  async function pingGemini() {
    setStatus("loading");
    setError("");
    setResult(null);
    try {
      const response = await fetch("/api/ping-gemini");
      const body = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(body.detail || `Request failed with status ${response.status}`);
      }
      setResult(body);
      setStatus("success");
    } catch (requestError) {
      setError(requestError.message);
      setStatus("error");
    }
  }

  return (
    <main className="container">
      <h1>Resume Analyzer</h1>
      <p className="subtitle">Stack check: frontend → backend → Gemini</p>

      <button type="button" onClick={pingGemini} disabled={status === "loading"}>
        {status === "loading" ? "Pinging Gemini…" : "Ping Gemini"}
      </button>

      {status === "success" && result && (
        <section className="result success" aria-live="polite">
          <p className="label">Response from {result.model}</p>
          <p>{result.response}</p>
        </section>
      )}

      {status === "error" && (
        <section className="result error" role="alert">
          <p className="label">Error</p>
          <p>{error}</p>
        </section>
      )}
    </main>
  );
}
