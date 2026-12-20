import { useState } from "react";
import { Card } from "../components/Card";
import { api } from "../services/api";

export function ApprovalCentrePage() {
  const [projectId, setProjectId] = useState("");
  const [content, setContent] = useState("");
  const [requiresRenewal, setRequiresRenewal] = useState(true);
  const [approvedBy, setApprovedBy] = useState("");
  const [rejectReason, setRejectReason] = useState("");
  const [rejectedBy, setRejectedBy] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleRequestApproval = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const data = await api.requestApproval({
        project_id: projectId,
        content: { text: content },
        requires_renewal: requiresRenewal,
      });
      setResult(data);
    } catch (err) {
      setError(err.message || "Approval request failed");
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const data = await api.approveContent({
        project_id: projectId,
        approved_by: approvedBy,
        notes: "",
      });
      setResult(data);
    } catch (err) {
      setError(err.message || "Approval failed");
    } finally {
      setLoading(false);
    }
  };

  const handleReject = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const data = await api.rejectContent({
        project_id: projectId,
        rejected_by: rejectedBy,
        reason: rejectReason,
      });
      setResult(data);
    } catch (err) {
      setError(err.message || "Rejection failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page approval-centre">
      <h1>Approval Centre</h1>
      <p className="subtitle">Human approval workflow before publishing</p>

      <div className="approval-section">
        <h2>Request Approval</h2>
        <form onSubmit={handleRequestApproval} className="approval-form">
          <div className="form-group">
            <label>Project ID</label>
            <input type="text" value={projectId} onChange={(e) => setProjectId(e.target.value)} placeholder="e.g. 1" />
          </div>
          <div className="form-group">
            <label>Content (JSON)</label>
            <textarea value={content} onChange={(e) => setContent(e.target.value)} rows="4" placeholder='{"title": "...", "script": "..."}' />
          </div>
          <div className="form-group">
            <label>
              <input type="checkbox" checked={requiresRenewal} onChange={(e) => setRequiresRenewal(e.target.checked)} />
              Require renewal if content changes
            </label>
          </div>
          <button type="submit" disabled={loading} className="btn btn-primary">
            {loading ? "Requesting..." : "Request Approval"}
          </button>
        </form>
      </div>

      <div className="approval-section">
        <h2>Approve / Reject</h2>
        <div className="form-row">
          <form onSubmit={handleApprove} className="approval-form">
            <div className="form-group">
              <label>Project ID</label>
              <input type="text" value={projectId} onChange={(e) => setProjectId(e.target.value)} placeholder="e.g. 1" />
            </div>
            <div className="form-group">
              <label>Approved By</label>
              <input type="text" value={approvedBy} onChange={(e) => setApprovedBy(e.target.value)} placeholder="Your name" />
            </div>
            <button type="submit" disabled={loading} className="btn btn-success">
              {loading ? "Approving..." : "Approve Content"}
            </button>
          </form>
          <form onSubmit={handleReject} className="approval-form">
            <div className="form-group">
              <label>Project ID</label>
              <input type="text" value={projectId} onChange={(e) => setProjectId(e.target.value)} placeholder="e.g. 1" />
            </div>
            <div className="form-group">
              <label>Rejected By</label>
              <input type="text" value={rejectedBy} onChange={(e) => setRejectedBy(e.target.value)} placeholder="Your name" />
            </div>
            <div className="form-group">
              <label>Reason</label>
              <input type="text" value={rejectReason} onChange={(e) => setRejectReason(e.target.value)} placeholder="Why rejected?" />
            </div>
            <button type="submit" disabled={loading} className="btn btn-danger">
              {loading ? "Rejecting..." : "Reject Content"}
            </button>
          </form>
        </div>
      </div>

      {error && <div className="error">Error: {error}</div>}

      {result && (
        <div className="result-card">
          <h2>Approval Result</h2>
          <p><strong>Status:</strong> <span className={`status-${result.status}`}>{result.status}</span></p>
          <p><strong>Project ID:</strong> {result.project_id}</p>
          {result.approved_by && <p><strong>Approved By:</strong> {result.approved_by}</p>}
          {result.approved_at && <p><strong>Approved At:</strong> {result.approved_at}</p>}
          {result.reason && <p><strong>Reason:</strong> {result.reason}</p>}
          <p>{result.message}</p>
        </div>
      )}
    </div>
  );
}
