import { useState, useEffect } from "react";
import { Card } from "../components/Card";
import { useNavigate, Link } from "react-router-dom";
import { api } from "../services/api";

export function OverviewPage() {
  const navigate = useNavigate();
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  useEffect(() => {
    api.getProjects()
      .then((data) => {
        setProjects(data.projects || []);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Failed to fetch projects:", err);
        setError(err.message || "Failed to load projects");
        setLoading(false);
      });
  }, []);
  
  if (loading) {
    return (
      <div className="page loading">
        <h1>Overview</h1>
        <p>Loading your projects...</p>
      </div>
    );
  }
  
  return (
    <div className="page overview">
      <h1>Dashboard Overview</h1>
      <p className="subtitle">Welcome to your AI Content Factory</p>
      
      {error && <div className="error">Error loading projects: {error}</div>}
      
      <div className="stats-grid">
        <Card className="stat-card">
          <div className="stat-icon">📝</div>
          <div className="stat-info">
            <div className="stat-value">{projects.length}</div>
            <div className="stat-label">Total Projects</div>
          </div>
        </Card>
        
        <Card className="stat-card">
          <div className="stat-icon">✅</div>
          <div className="stat-info">
            <div className="stat-value">{projects.filter(p => p.status === 'approved').length}</div>
            <div className="stat-label">Approved</div>
          </div>
        </Card>
        
        <Card className="stat-card">
          <div className="stat-icon">📤</div>
          <div className="stat-info">
            <div className="stat-value">{projects.filter(p => p.status === 'published').length}</div>
            <div className="stat-label">Published</div>
          </div>
        </Card>
        
        <Card className="stat-card">
          <div className="stat-icon">🤖</div>
          <div className="stat-info">
            <div className="stat-value">10</div>
            <div className="stat-label">AI Agents</div>
          </div>
        </Card>
      </div>
      
      <div className="projects-section">
        <h2>Recent Projects</h2>
        {projects.length === 0 ? (
          <p>No projects yet. Create one to get started.</p>
        ) : (
          <div className="projects-list">
            {projects.map((project) => (
              <div key={project.id} className="project-card">
                <div className="project-info">
                  <h3>{project.title}</h3>
                  <p><strong>Niche:</strong> {project.niche} | <strong>Language:</strong> {project.language}</p>
                  <p><strong>Status:</strong> <span className={`status-${project.status}`}>{project.status}</span></p>
                  <p><strong>Created:</strong> {new Date(project.created_at).toLocaleDateString()}</p>
                </div>
                <div className="project-actions">
                  <Link to={`/project/${project.id}`} className="btn btn-primary" style={{ padding: "0.4rem 0.8rem", fontSize: "0.85rem" }}>View Details</Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
      
      <div className="quick-actions">
        <h3>Quick Start</h3>
        <ul>
          <li><button onClick={() => navigate("/research")}>Start New Research</button></li>
          <li><button onClick={() => navigate("/script-studio")}>Script Studio</button></li>
          <li><button onClick={() => navigate("/translation-studio")}>Translation Studio</button></li>
          <li><button onClick={() => navigate("/approval-centre")}>Approval Centre</button></li>
          <li><button onClick={() => navigate("/analytics")}>View Analytics</button></li>
        </ul>
      </div>
    </div>
  );
}
