import { useState } from "react";
import { Card } from "../components/Card";
import { api } from "../services/api";

export function AnalyticsPage() {
  const [projectId, setProjectId] = useState("");
  const [platform, setPlatform] = useState("instagram_reels");
  const [views, setViews] = useState("");
  const [likes, setLikes] = useState("");
  const [shares, setShares] = useState("");
  const [comments, setComments] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleCollect = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const data = await api.collectAnalytics({
        project_id: projectId,
        platform,
        metrics: {
          views: parseInt(views) || 0,
          likes: parseInt(likes) || 0,
          shares: parseInt(shares) || 0,
          comments: parseInt(comments) || 0,
        },
      });
      setResult(data);
    } catch (err) {
      setError(err.message || "Analytics collection failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page analytics">
      <h1>Analytics</h1>
      <p className="subtitle">Track content performance metrics</p>

      <form onSubmit={handleCollect} className="analytics-form">
        <div className="form-group">
          <label>Project ID</label>
          <input type="text" value={projectId} onChange={(e) => setProjectId(e.target.value)} placeholder="e.g. 1" />
        </div>
        <div className="form-row">
          <div className="form-group">
            <label>Platform</label>
            <select value={platform} onChange={(e) => setPlatform(e.target.value)}>
              <option value="instagram_reels">Instagram Reels</option>
              <option value="youtube_shorts">YouTube Shorts</option>
            </select>
          </div>
        </div>
        <div className="form-row">
          <div className="form-group">
            <label>Views</label>
            <input type="number" value={views} onChange={(e) => setViews(e.target.value)} placeholder="0" />
          </div>
          <div className="form-group">
            <label>Likes</label>
            <input type="number" value={likes} onChange={(e) => setLikes(e.target.value)} placeholder="0" />
          </div>
          <div className="form-group">
            <label>Shares</label>
            <input type="number" value={shares} onChange={(e) => setShares(e.target.value)} placeholder="0" />
          </div>
          <div className="form-group">
            <label>Comments</label>
            <input type="number" value={comments} onChange={(e) => setComments(e.target.value)} placeholder="0" />
          </div>
        </div>
        <button type="submit" disabled={loading} className="btn btn-primary">
          {loading ? "Collecting..." : "Collect Analytics"}
        </button>
      </form>

      {error && <div className="error">Error: {error}</div>}

      {result && (
        <div className="result-card">
          <h2>Analytics Result</h2>
          <div className="stats-grid">
            <Card className="stat-card">
              <div className="stat-icon">👀</div>
              <div className="stat-info">
                <div className="stat-value">{result.metrics?.views}</div>
                <div className="stat-label">Views</div>
              </div>
            </Card>
            <Card className="stat-card">
              <div className="stat-icon">❤️</div>
              <div className="stat-info">
                <div className="stat-value">{result.metrics?.likes}</div>
                <div className="stat-label">Likes</div>
              </div>
            </Card>
            <Card className="stat-card">
              <div className="stat-icon">🔄</div>
              <div className="stat-info">
                <div className="stat-value">{result.metrics?.shares}</div>
                <div className="stat-label">Shares</div>
              </div>
            </Card>
            <Card className="stat-card">
              <div className="stat-icon">💬</div>
              <div className="stat-info">
                <div className="stat-value">{result.metrics?.comments}</div>
                <div className="stat-label">Comments</div>
              </div>
            </Card>
            <Card className="stat-card">
              <div className="stat-icon">📊</div>
              <div className="stat-info">
                <div className="stat-value">{result.engagement_rate}%</div>
                <div className="stat-label">Engagement Rate</div>
              </div>
            </Card>
          </div>
          <h3>Insights</h3>
          <ul>
            {(result.insights || []).map((insight, i) => (
              <li key={i}>{insight}</li>
            ))}
          </ul>
          <h3>Recommendations</h3>
          <ul>
            {(result.recommendations || []).map((rec, i) => (
              <li key={i}>{rec}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
