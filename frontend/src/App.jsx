import ChatWidget from "./ChatWidget";
import { useState } from "react";
import "./App.css";

const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const SAMPLE_MESSAGES = [
  {
    label: "Manglish KYC Scam",
    text: "Ningalude SBI account 24 manikkooril block aakum. Udane PAN & KYC update cheyyuka: bit.ly/sbi-kyc-fix",
  },
  {
    label: "Fake Job Offer",
    text: "Part-time work from home! Earn Rs 5000 daily by liking YouTube videos. Message on Telegram now.",
  },
  {
    label: "Safe Message",
    text: "Hey, are we still meeting at the college library at 4 PM for the project discussion?",
  },
];

function escapeRegex(str) {
  return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function renderHighlightedText(text, redFlags = []) {
  if (!text || !redFlags.length) return text;
  const phrases = redFlags.map((f) => escapeRegex(f.phrase)).filter(Boolean);
  if (!phrases.length) return text;

  const regex = new RegExp(`(${phrases.join("|")})`, "gi");
  const parts = text.split(regex);

  return parts.map((part, idx) =>
    phrases.some((p) => new RegExp(`^${p}$`, "i").test(part)) ? (
      <mark key={idx} className="flag-highlight">
        {part}
      </mark>
    ) : (
      <span key={idx}>{part}</span>
    )
  );
}

export default function App() {
  const [mode, setMode] = useState("text"); // "text" | "image"
  const [message, setMessage] = useState("");
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [copied, setCopied] = useState(false);
  const [feedbackSent, setFeedbackSent] = useState(null); // null | "up" | "down"

  const handleFileChange = (e) => {
    const selected = e.target.files?.[0];
    if (!selected) return;
    setFile(selected);
    setPreviewUrl(URL.createObjectURL(selected));
    setError("");
    setResult(null);
  };

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setError("");
    setResult(null);
    setCopied(false);
    setFeedbackSent(null);

    if (mode === "text" && !message.trim()) {
      setError("Please enter a message to analyze.");
      return;
    }
    if (mode === "image" && !file) {
      setError("Please upload a screenshot first.");
      return;
    }

    setLoading(true);
    try {
      let response;
      if (mode === "text") {
        response = await fetch(`${API_BASE}/predict-text`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message }),
        });
      } else {
        const formData = new FormData();
        formData.append("file", file);
        response = await fetch(`${API_BASE}/predict-image`, {
          method: "POST",
          body: formData,
        });
      }

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Analysis failed.");
      }
      setResult(data);
    } catch (err) {
      setError(
        err.message === "Failed to fetch"
          ? "Cannot reach Sentra backend. Make sure FastAPI is running on port 8000."
          : err.message
      );
    } finally {
      setLoading(false);
    }
  };

  const handleCopyWarning = async () => {
    if (!result) return;
    const flags = result.red_flags?.map((f) => f.phrase).join(", ") || "None";
    const summary = [
      `⚠️ Sentra AI Scam Alert`,
      `Verdict: ${result.classification} (${result.risk_score}% Risk)`,
      `Category: ${result.scam_type}`,
      `Red Flags: ${flags}`,
      `Advice: ${result.advice}`,
      `— Verified via Sentra AI Fraud Shield`,
    ].join("\n");

    try {
      await navigator.clipboard.writeText(summary);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {
      setError("Could not copy to clipboard.");
    }
  };

  const handleFeedback = async (isAccurate) => {
    if (!result || feedbackSent) return;
    setFeedbackSent(isAccurate ? "up" : "down");
    try {
      await fetch(`${API_BASE}/feedback`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: result.extracted_text || message,
          predicted_label: result.classification,
          risk_score: result.risk_score,
          is_accurate: isAccurate,
        }),
      });
    } catch {
      // Keep UI responsive even if logging fails silently
    }
  };

  const getStatusClass = (classification) => {
    if (classification === "Scam") return "status-scam";
    if (classification === "Suspicious") return "status-suspicious";
    return "status-safe";
  };

  return (
    <div className="page">
      <header className="header">
        <div className="badge">AI Fraud Shield</div>
        <h1>Sentra</h1>
        <p>Instant English &amp; Manglish scam detection for messages and screenshots.</p>
      </header>

      <main className="card">
        <div className="tabs">
          <button
            type="button"
            className={mode === "text" ? "tab active" : "tab"}
            onClick={() => {
              setMode("text");
              setError("");
              setResult(null);
            }}
          >
            Paste Text
          </button>
          <button
            type="button"
            className={mode === "image" ? "tab active" : "tab"}
            onClick={() => {
              setMode("image");
              setError("");
              setResult(null);
            }}
          >
            Upload Screenshot (OCR)
          </button>
        </div>

        <form onSubmit={handleAnalyze}>
          {mode === "text" ? (
            <div className="input-section">
              <textarea
                rows={5}
                placeholder="Paste a suspicious SMS, WhatsApp, or email message (English or Manglish)..."
                value={message}
                onChange={(e) => setMessage(e.target.value)}
              />
              <div className="samples">
                <span>Try a sample:</span>
                {SAMPLE_MESSAGES.map((s) => (
                  <button
                    key={s.label}
                    type="button"
                    className="sample-btn"
                    onClick={() => {
                      setMessage(s.text);
                      setError("");
                      setResult(null);
                    }}
                  >
                    {s.label}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="input-section">
              <label className="upload-box">
                <input
                  type="file"
                  accept="image/*"
                  onChange={handleFileChange}
                  hidden
                />
                {previewUrl ? (
                  <img src={previewUrl} alt="Screenshot preview" className="preview-img" />
                ) : (
                  <div className="upload-placeholder">
                    <strong>Click to upload a screenshot</strong>
                    <span>PNG, JPG, or WEBP</span>
                  </div>
                )}
              </label>
              {file && <p className="file-name">Selected: {file.name}</p>}
            </div>
          )}

          {error && <div className="error-box">{error}</div>}

          <button type="submit" className="analyze-btn" disabled={loading}>
            {loading ? "Analyzing..." : mode === "text" ? "Analyze Message" : "Scan Screenshot"}
          </button>
        </form>

        {result && (
          <section className={`result-card ${getStatusClass(result.classification)}`}>
            <div className="result-header">
              <div>
                <span className="result-label">Verdict</span>
                <h2>{result.classification}</h2>
              </div>
              <div className="score-pill">{result.risk_score}% Risk</div>
            </div>

            <div className="meter-track">
              <div
                className="meter-fill"
                style={{ width: `${Math.min(100, Math.max(0, result.risk_score))}%` }}
              />
            </div>

            <div className="result-meta">
              <div>
                <strong>Category:</strong> {result.scam_type}
              </div>
              <div>
                <strong>Response Time:</strong> {result.latency_ms} ms
              </div>
            </div>

            <p className="advice">{result.advice}</p>

            {/* Explainable AI: Highlighted Message & Red-Flag Triggers */}
            {result.red_flags?.length > 0 && (
              <div className="xai-box">
                <strong>Detected Red Flags ({result.red_flags.length}):</strong>
                <p className="highlighted-text">
                  {renderHighlightedText(result.extracted_text, result.red_flags)}
                </p>
                <div className="flag-list">
                  {result.red_flags.map((flag, idx) => (
                    <span key={idx} className="flag-chip">
                      <span className="flag-phrase">"{flag.phrase}"</span>
                      <span className="flag-reason">{flag.reason}</span>
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* URL Inspector */}
            {result.urls?.length > 0 && (
              <div className="xai-box">
                <strong>URL Inspector ({result.urls.length}):</strong>
                <div className="url-list">
                  {result.urls.map((item, idx) => (
                    <div key={idx} className="url-item">
                      <div className="url-top">
                        <code className="url-text">{item.url}</code>
                        <span
                          className={`url-badge ${
                            item.risk === "High" ? "url-high" : "url-caution"
                          }`}
                        >
                          {item.risk} Risk
                        </span>
                      </div>
                      <ul className="url-warnings">
                        {item.warnings.map((w, wIdx) => (
                          <li key={wIdx}>{w}</li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* OCR Text fallback when no red flags were found */}
            {result.input_type === "ocr" && !result.red_flags?.length && (
              <div className="ocr-box">
                <strong>Extracted OCR Text:</strong>
                <p>{result.extracted_text}</p>
              </div>
            )}

            {/* Sprint 6: Shareable Safety Card & Feedback Loop */}
            <div className="action-bar">
              <button type="button" className="share-btn" onClick={handleCopyWarning}>
                {copied ? "✓ Warning Copied!" : "📋 Copy Warning for WhatsApp"}
              </button>

              <div className="feedback-row">
                {feedbackSent ? (
                  <span className="feedback-thanks">Thanks for your feedback!</span>
                ) : (
                  <>
                    <span>Accurate?</span>
                    <button
                      type="button"
                      className="fb-btn"
                      onClick={() => handleFeedback(true)}
                      aria-label="Thumbs up"
                    >
                      👍
                    </button>
                    <button
                      type="button"
                      className="fb-btn"
                      onClick={() => handleFeedback(false)}
                      aria-label="Thumbs down"
                    >
                      👎
                    </button>
                  </>
                )}
              </div>
            </div>
          </section>
        )}
      </main>

      <ChatWidget result={result} apiBase={API_BASE} />
    </div>
  );
}