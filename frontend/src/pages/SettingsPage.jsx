import { useEffect, useState } from "react";
import { Card } from "../components/Card";
import { api } from "../services/api";

export function SettingsPage() {
  const [defaultProvider, setDefaultProvider] = useState("gemini");
  const [defaultLanguages, setDefaultLanguages] = useState("en,ta,hi");
  const [debugMode, setDebugMode] = useState(true);
  const [supportedPlatforms, setSupportedPlatforms] = useState("instagram,youtube");
  const [status, setStatus] = useState(null);
  const [statusError, setStatusError] = useState(null);
  const [loadingStatus, setLoadingStatus] = useState(false);

  const loadStatus = async () => {
    setLoadingStatus(true);
    setStatusError(null);
    try {
      const data = await api.getStatus();
      setStatus(data);
    } catch (err) {
      setStatusError(err.message || "Could not load system status");
    } finally {
      setLoadingStatus(false);
    }
  };

  useEffect(() => {
    loadStatus();
  }, []);

  const providers = [
    { value: "gemini", label: "Google Gemini" },
    { value: "openrouter", label: "OpenRouter" },
    { value: "openai", label: "OpenAI" },
  ];

  const handleSave = (e) => {
    e.preventDefault();
    // In a real app, this would save to .env or a settings API
    alert("Settings saved (stored in memory only - restart backend to apply .env changes)");
  };

  return (
    <div className="page settings">
      <h1>Settings</h1>
      <p className="subtitle">Configure AI Content Factory</p>

      <div className="settings-section">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <h2>System Diagnostics</h2>
          <button type="button" className="btn" onClick={loadStatus} disabled={loadingStatus}>
            {loadingStatus ? "Refreshing..." : "Refresh"}
          </button>
        </div>
        {statusError && <p className="helper" style={{ color: "#f87171" }}>⚠️ {statusError}</p>}
        {status && (
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "12px", marginTop: "12px" }}>
            <Card title="API Status" value={`${status.status} (v${status.version})`} />
            <Card title="Database" value={status.database?.healthy ? "Healthy" : "Unhealthy"} />
            <Card title="FFmpeg" value={status.ffmpeg?.available ? "Available" : "Not Found"} />
            <Card title="Projects" value={String(status.database?.counts?.projects ?? 0)} />
            <Card title="Agent Tasks" value={String(status.database?.counts?.tasks ?? 0)} />
            <Card title="Approvals" value={String(status.database?.counts?.approvals ?? 0)} />
            <Card title="Publications" value={String(status.database?.counts?.publications ?? 0)} />
          </div>
        )}
        {status?.ai_providers?.configured && (
          <p className="helper" style={{ marginTop: "12px" }}>
            Configured AI Providers:{" "}
            {Object.entries(status.ai_providers.configured)
              .map(([name, ok]) => `${name}: ${ok ? "✅" : "⚠️"}`)
              .join(" | ")}
          </p>
        )}
      </div>

      <form onSubmit={handleSave} className="settings-form">
        <div className="settings-section">
          <h2>AI Provider</h2>
          <div className="form-group">
            <label>Default AI Provider</label>
            <select value={defaultProvider} onChange={(e) => setDefaultProvider(e.target.value)}>
              {providers.map((p) => (
                <option key={p.value} value={p.value}>{p.label}</option>
              ))}
            </select>
            <p className="helper">Gemini is prioritized. OpenRouter and OpenAI are alternatives.</p>
          </div>
          <div className="form-group">
            <label>Default Languages</label>
            <input type="text" value={defaultLanguages} onChange={(e) => setDefaultLanguages(e.target.value)} placeholder="en,ta,hi" />
            <p className="helper">Comma-separated language codes (en, ta, hi, es, fr, ...)</p>
          </div>
          <div className="form-group">
            <label>Supported Platforms</label>
            <input type="text" value={supportedPlatforms} onChange={(e) => setSupportedPlatforms(e.target.value)} placeholder="instagram,youtube" />
            <p className="helper">Comma-separated platform names.</p>
          </div>
        </div>

        <div className="settings-section">
          <h2>Application</h2>
          <div className="form-group">
            <label>
              <input type="checkbox" checked={debugMode} onChange={(e) => setDebugMode(e.target.checked)} />
              Debug Mode
            </label>
            <p className="helper">Enable verbose logging and error details.</p>
          </div>
        </div>

        <div className="settings-section">
          <h2>Safety & Compliance</h2>
          <ul className="safety-list">
            <li>✅ Never publish without explicit human approval</li>
            <li>✅ Never invent news, facts or statistics</li>
            <li>✅ Never store social media passwords (OAuth only)</li>
            <li>✅ Never overwrite original videos</li>
            <li>✅ Require renewed approval if approved content changes</li>
          </ul>
        </div>

        <button type="submit" className="btn btn-primary">Save Settings</button>
      </form>
    </div>
  );
}
