import { useState, useEffect } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import { api } from "../services/api";

export function ProjectDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [project, setProject] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  useEffect(() => {
    const loadProject = async () => {
      try {
        const [projData, tasksData] = await Promise.all([
          api.getProject(id),
          api.getProjectTasks(id),
        ]);
        setProject(projData.project);
        setTasks(tasksData.tasks || []);
      } catch (err) {
        setError(err.message || "Failed to load project");
      } finally {
        setLoading(false);
      }
    };
    
    if (id) loadProject();
  }, [id]);
  
  if (loading) {
    return (
      <div className="page loading">
        <h1>Loading Project...</h1>
      </div>
    );
  }
  
  if (error) {
    return (
      <div className="page loading">
        <h1>Error</h1>
        <p className="error">{error}</p>
        <button onClick={() => navigate("/")} className="btn btn-primary">Back to Overview</button>
      </div>
    );
  }
  
  if (!project) {
    return (
      <div className="page loading">
        <h1>Project not found</h1>
        <button onClick={() => navigate("/")} className="btn btn-primary">Back to Overview</button>
      </div>
    );
  }
  
  return (
    <div className="page project-detail">
      <div className="page-header">
        <Link to="/" className="btn btn-primary" style={{ padding: "0.4rem 0.8rem", fontSize: "0.85rem" }}>← Back</Link>
        <h1>Project: {project.title}</h1>
      </div>
      
      <div className="project-header-card">
        <p><strong>ID:</strong> {project.id}</p>
        <p><strong>Niche:</strong> {project.niche}</p>
        <p><strong>Language:</strong> {project.language}</p>
        <p><strong>Status:</strong> <span className={`status-${project.status}`}>{project.status}</span></p>
        <p><strong>Created:</strong> {new Date(project.created_at).toLocaleString()}</p>
        {project.updated_at && <p><strong>Updated:</strong> {new Date(project.updated_at).toLocaleString()}</p>}
        {project.script && (
          <div style={{ marginTop: "1rem" }}>
            <strong>Script:</strong>
            <pre style={{ background: "#1a1a24", padding: "0.75rem", borderRadius: "6px", fontSize: "0.85rem", overflow: "auto" }}>{project.script}</pre>
          </div>
        )}
      </div>
      
      <h2>Agent Tasks ({tasks.length})</h2>
      {tasks.length === 0 ? (
        <p>No tasks recorded yet.</p>
      ) : (
        <div className="tasks-list">
          {tasks.map((task) => (
            <div key={task.id} className="task-card">
              <div className="task-header">
                <span className={`task-status-${task.task_status}`}>{task.agent_name}</span>
                <span className="task-time">{new Date(task.created_at).toLocaleTimeString()}</span>
              </div>
              {task.output_data && (
                <div className="task-output">
                  {task.agent_name === "research" && task.output_data.result && (
                    <>
                      <p><strong>Summary:</strong> {task.output_data.result}</p>
                      <p><strong>Confidence:</strong> {task.output_data.confidence}</p>
                    </>
                  )}
                  {task.agent_name === "script_writer" && task.output_data.title && (
                    <>
                      <p><strong>Title:</strong> {task.output_data.title}</p>
                      <p><strong>Duration:</strong> {task.output_data.duration_estimates?.total}s</p>
                    </>
                  )}
                  {task.agent_name === "translation" && task.output_data.translated_text && (
                    <>
                      <p><strong>Translation:</strong> {task.output_data.translated_text}</p>
                      <p><strong>Quality:</strong> {task.output_data.quality_score}</p>
                    </>
                  )}
                  {task.agent_name === "quality_control" && (
                    <>
                      <p><strong>Passed:</strong> {String(task.output_data.passed)}</p>
                      <p><strong>Score:</strong> {task.output_data.quality_score}</p>
                    </>
                  )}
                  {task.agent_name === "approval" && (
                    <p><strong>Status:</strong> {task.output_data.status}</p>
                  )}
                  {task.agent_name === "publishing" && (
                    <>
                      <p><strong>Status:</strong> {task.output_data.status}</p>
                      <p><strong>Platform:</strong> {task.output_data.platform}</p>
                    </>
                  )}
                  {task.agent_name === "analytics" && (
                    <p><strong>Engagement:</strong> {task.output_data.engagement_rate}%</p>
                  )}
                  {task.error_details && <p className="error"><strong>Error:</strong> {task.error_details}</p>}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
      
      <div className="quick-actions project-detail">
        <h3>Next Actions</h3>
        <ul>
          {project.status === "researching" && (
            <li><button onClick={() => navigate(`/script-studio`)}>Write Script</button></li>
          )}
          {project.status === "approved" && (
            <li><button onClick={() => navigate("/publishing")}>Publish Content</button></li>
          )}
          {project.status === "published" && (
            <li><button onClick={() => navigate("/analytics")}>View Analytics</button></li>
          )}
        </ul>
      </div>
    </div>
  );
}
