import { useState } from "react";
import { Card } from "../components/Card";
import { api } from "../services/api";

export function PublishingPage() {
  const [projectId, setProjectId] = useState("");
  const [platform, setPlatform] = useState("instagram_reels");
  const [videoPath, setVideoPath] = useState("");
  const [approvalId, setApprovalId] = useState("");
  const [caption, setCaption] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handlePublish = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const data = await api.publishContent({
        project_id: projectId,
        platform,
        video_path: videoPath || undefined,
        approval_id: approvalId || undefined,
        caption,
      });
      setResult(data);
    } catch (err) {
      setError(err.message || "Publishing failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page publishing">
      <h1>Publishing</h1>
      <p className="subtitle">Publish approved content to social platforms</p>

      <form onSubmit={handlePublish} className="publish-form">
        <div className="form-group">
          <label>Project ID</label>
          <input type="text" value={projectId} onChange={(e) => setProjectId(e.target.value)} placeholder="e.g. 1" />
        </div>
        <div className="form-group">
          <label>Platform</label>
          <select value={platform} onChange={(e) => setPlatform(e.target.value)}>
            <option value="instagram_reels">Instagram Reels</option>
            <option value="youtube_shorts">YouTube Shorts</option>
          </select>
        </div>
        <div className="form-group">
          <label>Video Path (optional)</label>
          <input type="text" value={videoPath} onChange={(e) => setVideoPath(e.target.value)} placeholder="data/videos/project_1_instagram_reels.mp4" />
        </div>
        <div className="form-group">
          <label>Approval ID (required)</label>
          <input type="text" value={approvalId} onChange={(e) => setApprovalId(e.target.value)} placeholder="Approval reference" />
          <p className="helper">Publishing is blocked without an approval record.</p>
        </div>
        <div className="form-group">
          <label>Caption</label>
          <textarea value={caption} onChange={(e) => setCaption(e.target.value)} rows="3" placeholder="Write your caption..." />
        </div>
        <button type="submit" disabled={loading} className="btn btn-primary">
          {loading ? "Publishing..." : "Publish Content"}
        </button>
      </form>

      {error && <div className="error">Error: {error}</div>}

      {result && (
        <div className="result-card">
          <h2>Publishing Result</h2>
          <p><strong>Status:</strong> <span className={`status-${result.status}`}>{result.status}</span></p>
          <p><strong>Platform:</strong> {result.platform}</p>
          <p><strong>Project ID:</strong> {result.project_id}</p>
          {result.caption && <p><strong>Caption:</strong> {result.caption}</p>}
          {result.published_at && <p><strong>Published At:</strong> {result.published_at}</p>}
          {result.platform_media_id && <p><strong>Media ID:</strong> {result.platform_media_id}</p>}
          {result.error && <p className="error"><strong>Error:</strong> {result.error}</p>}
          {result.message && <p className="notes">{result.message}</p>}
        </div>
      )}
    </div>
  );
}
