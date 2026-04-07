import { useEffect, useMemo, useState } from "react";
import axios from "axios";
import Auth from "./Auth";

const typeOptions = [
  { value: "text", label: "Text" },
  { value: "url", label: "URL" },
  { value: "video", label: "Video" },
];

const placeholderMap = {
  text: "Paste a news headline or article here...",
  url: "Enter a full article URL, for example https://example.com/news",
  video: "Enter a YouTube video link to analyze transcript...",
};

function App() {
  const [user, setUser] = useState(null);
  const [inputType, setInputType] = useState("text");
  const [inputValue, setInputValue] = useState("");
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const badgeColor = useMemo(() => {
    if (!result) return "#334155";
    return result.prediction === "REAL" ? "#16a34a" : "#dc2626";
  }, [result]);

  const historyCount = history.length;

  useEffect(() => {
    const savedUser = localStorage.getItem("user");
    if (savedUser) {
      const userData = JSON.parse(savedUser);
      setUser(userData);
      fetchHistory(userData.user_id);
    }
  }, []);

  function handleLogin(userData) {
    setUser(userData);
    localStorage.setItem("user", JSON.stringify(userData));
    fetchHistory(userData.user_id);
  }

  function handleLogout() {
    setUser(null);
    setHistory([]);
    setResult(null);
    setInputValue("");
    localStorage.removeItem("user");
  }

  async function fetchHistory(userId = null) {
    try {
      const response = await axios.get(`/api/history`, {
        params: userId ? { user_id: userId } : {},
      });
      setHistory(response.data.history || []);
    } catch (err) {
      console.error(err);
    }
  }

  async function handleAnalyze() {
    setError("");
    setResult(null);

    if (!inputValue.trim()) {
      setError("Please provide text, a URL, or a YouTube link.");
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`/api/predict`, {
        input: inputValue,
        type: inputType,
      });

      const prediction = response.data;
      setResult(prediction);

      await axios.post(`/api/save`, {
        input: inputValue,
        type: inputType,
        prediction: prediction.prediction,
        confidence: prediction.confidence,
        processed_text: prediction.processed_text,
        user_id: user?.user_id,
      });

      fetchHistory(user?.user_id);
    } catch (err) {
      const message = err?.response?.data?.detail || err.message || "Something went wrong.";
      setError(message);
    } finally {
      setLoading(false);
    }
  }

  if (!user) {
    return <Auth onLogin={handleLogin} />;
  }

  return (
    <div className="page-shell">
      <header className="hero">
        <div className="hero-copy">
          <span className="eyebrow">AI-powered credibility engine</span>
          <h1>Fake News Detector AI</h1>
          <p>
            Analyze headlines, articles, URLs, and YouTube transcripts with a trustworthy real/fake classifier,
            confidence scoring, and keyword explanations.
          </p>
          <div className="hero-badges">
            <span>Text</span>
            <span>URL</span>
            <span>Video</span>
            <span>TF-IDF + Logistic Regression</span>
          </div>
        </div>

        <div className="hero-stats">
          <div className="stat-card">
            <span className="stat-title">User</span>
            <strong>{user?.name || user?.email}</strong>
          </div>
          <div className="stat-card">
            <span className="stat-title">Saved checks</span>
            <strong>{historyCount}</strong>
          </div>
          <div className="stat-card">
            <span className="stat-title">Latest result</span>
            <strong>{result ? result.prediction : "—"}</strong>
          </div>
          <button className="logout-button" onClick={handleLogout}>
            Sign Out
          </button>
        </div>
      </header>

      <main className="content-grid">
        <section className="panel input-panel">
          <div className="panel-header">
            <div>
              <h2>Analyze News</h2>
              <p>Submit any supported source and get a prediction instantly.</p>
            </div>
            <span className="pill">No signup required</span>
          </div>

          <div className="field-row">
            <label htmlFor="inputType">Input type</label>
            <select id="inputType" value={inputType} onChange={(e) => setInputType(e.target.value)}>
              {typeOptions.map((item) => (
                <option key={item.value} value={item.value}>
                  {item.label}
                </option>
              ))}
            </select>
          </div>

          <div className="field-row">
            <label htmlFor="inputValue">Input content</label>
            <textarea
              id="inputValue"
              rows="7"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              placeholder={placeholderMap[inputType]}
            />
          </div>

          {error && <div className="toast error">{error}</div>}

          <button className="primary-button" onClick={handleAnalyze} disabled={loading}>
            {loading ? "Analyzing..." : "Analyze News"}
          </button>

          {result && (
            <div className="result-card">
              <div className="result-title">
                <div>
                  <span>Prediction</span>
                  <h3 style={{ color: badgeColor }}>{result.prediction}</h3>
                </div>
                <div className="result-badge" style={{ backgroundColor: badgeColor }}>
                  {result.prediction}
                </div>
              </div>

              <div className="progress-row">
                <div>
                  <p className="progress-label">Confidence</p>
                  <div className="progress-bar">
                    <div
                      className="progress-fill"
                      style={{ width: `${Math.round(result.confidence * 100)}%`, background: badgeColor }}
                    />
                  </div>
                </div>
                <span className="confidence-value">{Math.round(result.confidence * 100)}%</span>
              </div>

              <div className="explanation">
                <h3>Explanation</h3>
                <p>{result.explanation || "No explanation available."}</p>
              </div>
            </div>
          )}
        </section>

        <section className="panel history-panel">
          <div className="panel-header history-header">
            <div>
              <h2>History</h2>
              <p>Review your latest real/fake checks and confidence levels.</p>
            </div>
            <span className="history-counter">{historyCount} entries</span>
          </div>

          <div className="history-list">
            {history.length === 0 ? (
              <div className="empty-state">No saved history yet.</div>
            ) : (
              history.map((item) => (
                <article key={item.prediction_id} className="history-item">
                  <div className="history-top">
                    <span className="tag">{item.input_type.toUpperCase()}</span>
                    <span className={`status ${item.result.toLowerCase()}`}>{item.result}</span>
                  </div>
                  <p className="history-text">{item.input_content}</p>
                  <div className="history-meta">
                    <span>{Math.round(item.confidence_score * 100)}% confidence</span>
                    <span>{new Date(item.created_at).toLocaleString()}</span>
                  </div>
                </article>
              ))
            )}
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;
