import { useState } from "react";
import { Card } from "../components/Card";
import { api } from "../services/api";

export function TranslationStudioPage() {
  const [sourceText, setSourceText] = useState("");
  const [targetLanguage, setTargetLanguage] = useState("ta");
  const [sourceLanguage, setSourceLanguage] = useState("en");
  const [preserveTone, setPreserveTone] = useState(true);
  const [projectId, setProjectId] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleTranslate = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const data = await api.translate({
        source_text: sourceText,
        target_language: targetLanguage,
        source_language: sourceLanguage,
        preserve_tone: preserveTone,
        project_id: projectId || undefined,
      });
      setResult(data);
    } catch (err) {
      setError(err.message || "Translation failed");
    } finally {
      setLoading(false);
    }
  };

  const languages = {
    en: "English",
    ta: "Tamil",
    hi: "Hindi",
    es: "Spanish",
    fr: "French",
    de: "German",
    zh: "Chinese",
    ja: "Japanese",
    ar: "Arabic",
  };

  return (
    <div className="page translation-studio">
      <h1>Translation Studio</h1>
      <p className="subtitle">Translate scripts preserving conversational tone</p>

      <form onSubmit={handleTranslate} className="translation-form">
        <div className="form-group">
          <label>Source Text</label>
          <textarea
            value={sourceText}
            onChange={(e) => setSourceText(e.target.value)}
            rows="6"
            placeholder="Enter text to translate..."
          />
        </div>
        <div className="form-row">
          <div className="form-group">
            <label>Source Language</label>
            <select value={sourceLanguage} onChange={(e) => setSourceLanguage(e.target.value)}>
              {Object.entries(languages).map(([code, name]) => (
                <option key={code} value={code}>{name}</option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label>Target Language</label>
            <select value={targetLanguage} onChange={(e) => setTargetLanguage(e.target.value)}>
              {Object.entries(languages).map(([code, name]) => (
                <option key={code} value={code}>{name}</option>
              ))}
            </select>
          </div>
        </div>
        <div className="form-group">
          <label>
            <input
              type="checkbox"
              checked={preserveTone}
              onChange={(e) => setPreserveTone(e.target.checked)}
            />
            Preserve conversational tone
          </label>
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
          {loading ? "Translating..." : "Translate"}
        </button>
      </form>

      {error && <div className="error">Error: {error}</div>}

      {result && (
        <div className="result-card">
          <h2>Translation Result</h2>
          <p><strong>Quality Score:</strong> {result.quality_score}</p>
          <p><strong>Via:</strong> {result.metadata?.translation_via}</p>
          <h3>Translated Text</h3>
          <p>{result.translated_text}</p>
          <p className="notes">{result.notes}</p>
        </div>
      )}
    </div>
  );
}
