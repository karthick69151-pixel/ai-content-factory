import { useState } from "react";
import { Card } from "../components/Card";
import { api } from "../services/api";

export function ScriptStudioPage() {
  const [verifiedFacts, setVerifiedFacts] = useState({ verified_claims: [] });
  const [niche, setNiche] = useState("technology");
  const [language, setLanguage] = useState("en");
  const [videoFormat, setVideoFormat] = useState("instagram_reels");
  const [tone, setTone] = useState("educational");
  const [projectId, setProjectId] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleScript = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const data = await api.scriptWriter({
        verified_facts: verifiedFacts,
        niche,
        language,
        video_format: videoFormat,
        tone,
        project_id: projectId || undefined,
      });
      setResult(data);
    } catch (err) {
      setError(err.message || "Script generation failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page script-studio">
      <h1>Script Studio</h1>
      <p className="subtitle">Create video scripts from verified facts</p>

      <form onSubmit={handleScript} className="script-form">
        <div className="form-group">
          <label>Verified Facts (JSON)</label>
          <textarea
            value={JSON.stringify(verifiedFacts, null, 2)}
            onChange={(e) => {
              try {
                setVerifiedFacts(JSON.parse(e.target.value));
              } catch {
                // ignore invalid JSON while typing
              }
            }}
            rows="6"
            placeholder='{"verified_claims": [{"text": "...", "source_url": "..."}]}'
          />
        </div>
        <div className="form-row">
          <div className="form-group">
            <label>Niche</label>
            <select value={niche} onChange={(e) => setNiche(e.target.value)}>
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
            <select value={language} onChange={(e) => setLanguage(e.target.value)}>
              <option value="en">English</option>
              <option value="ta">Tamil</option>
              <option value="hi">Hindi</option>
            </select>
          </div>
        </div>
        <div className="form-row">
          <div className="form-group">
            <label>Video Format</label>
            <select value={videoFormat} onChange={(e) => setVideoFormat(e.target.value)}>
              <option value="instagram_reels">Instagram Reels</option>
              <option value="youtube_shorts">YouTube Shorts</option>
            </select>
          </div>
          <div className="form-group">
            <label>Tone</label>
            <select value={tone} onChange={(e) => setTone(e.target.value)}>
              <option value="educational">Educational</option>
              <option value="entertaining">Entertaining</option>
              <option value="inspirational">Inspirational</option>
              <option value="professional">Professional</option>
            </select>
          </div>
        </div>
        <div className="form-group">
          <label>Project ID (optional)</label>
          <input
            type="text"
            value={projectId}
            onChange={(e) => setProjectId(e.target.value)}
            placeholder="e.g. 1"
          />
        </div>
        <button type="submit" disabled={loading} className="btn btn-primary">
          {loading ? "Writing script..." : "Generate Script"}
        </button>
      </form>

      {error && <div className="error">Error: {error}</div>}

      {result && (
        <div className="result-card">
          <h2>Generated Script</h2>
          <p><strong>Title:</strong> {result.title}</p>
          <p><strong>Hook:</strong> {result.hook}</p>
          <p><strong>Duration:</strong> {result.duration_estimates?.total} seconds</p>
          <p><strong>Generated via:</strong> {result.metadata?.generated_via}</p>
          <h3>Narration</h3>
          <p>{result.narration}</p>
          <h3>CTA</h3>
          <p>{result.cta}</p>
          <h3>Scenes</h3>
          {(result.scenes || []).map((s, i) => (
            <div key={i} className="scene">
              <strong>Scene {s.scene_number}</strong> ({s.duration}s): {s.description}
              <br />
              <span className="scene-detail">Visual: {s.visual_cue}</span>
              <br />
              <span className="scene-detail">Audio: {s.audio_cue}</span>
            </div>
          ))}
          <h3>Source References</h3>
          <ul>
            {(result.source_references || []).map((ref, i) => (
              <li key={i}>
                <strong>{ref.claim}</strong> — {ref.source}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
