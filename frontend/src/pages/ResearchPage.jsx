import { useState } from "react";
import { Card } from "../components/Card";
import { api } from "../services/api";

export function ResearchPage() {
  const [niche, setNiche] = useState("technology");
  const [language, setLanguage] = useState("en");
  const [focus, setFocus] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleResearch = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      // Create a project first
      const projectData = await api.createProject({
        title: `${niche} content project`,
        niche,
        language,
      });
      const projectId = projectData.project?.id;

      // Run research
      const data = await api.research({
        niche,
        language,
        focus,
        project_id: String(projectId),
      });
      setResult(data);
    } catch (err) {
      setError(err.message || "Research failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page research">
      <h1>Research Agent</h1>
      <p className="subtitle">Gather niche information with source citations</p>

      <form onSubmit={handleResearch} className="research-form">
        <div className="form-group">
          <label>Niche</label>
          <select
            value={niche}
            onChange={(e) => setNiche(e.target.value)}
          >
            <option value="technology">Technology</option>
            <option value="education">Education</option>
            <option value="business">Business</option>
            <option value="entertainment">Entertainment</option>
            <option value="science">Science</option>
            <option value="lifestyle">Lifestyle</option>
            <option value="finance">Finance</option>
          </select>
        </div>
        <div className="form-group">
          <label>Language</label>
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
          >
            <option value="en">English</option>
            <option value="ta">Tamil</option>
            <option value="hi">Hindi</option>
          </select>
        </div>
        <div className="form-group">
          <label>Focus (optional)</label>
          <input
            type="text"
            value={focus}
            onChange={(e) => setFocus(e.target.value)}
            placeholder="e.g. AI, climate change, finance"
          />
        </div>
        <button type="submit" disabled={loading} className="btn btn-primary">
          {loading ? "Researching..." : "Start Research"}
        </button>
      </form>

      {error && <div className="error">Error: {error}</div>}

      {result && (
        <div className="result-card">
          <h2>Research Results</h2>
          <p><strong>Status:</strong> {result.status}</p>
          <p><strong>Provider:</strong> {result.provider} ({result.model})</p>
          <p><strong>Generated via:</strong> {result.metadata?.generated_via}</p>
          <p><strong>Summary:</strong> {result.result}</p>
          <p><strong>Confidence:</strong> {result.confidence}</p>
          <h3>Sources</h3>
          <ul>
            {(result.sources || []).map((s, i) => (
              <li key={i}>
                <strong>{s.text}</strong> ({s.source_type})
                {s.claim && (
                  <>
                    <br />
                    <em>{s.claim}</em>
                  </>
                )}
              </li>
            ))}
          </ul>
          {result.topic_angles && result.topic_angles.length > 0 && (
            <>
              <h3>Topic Angles</h3>
              <ul>
                {result.topic_angles.map((a, i) => (
                  <li key={i}>
                    <strong>{a.title}:</strong> {a.description}
                  </li>
                ))}
              </ul>
            </>
          )}
        </div>
      )}
    </div>
  );
}
