import { useState } from "react";
import { Card } from "../components/Card";

export function SettingsPage() {
  const [defaultProvider, setDefaultProvider] = useState("gemini");
  const [defaultLanguages, setDefaultLanguages] = useState("en,ta,hi");
  const [debugMode, setDebugMode] = useState(true);
  const [supportedPlatforms, setSupportedPlatforms] = useState("instagram,youtube");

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
