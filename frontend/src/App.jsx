import { useEffect, useState } from "react";
import QueryInput from "./components/QueryInput";
import AgentCard from "./components/AgentCard";
import ConsensusPanel from "./components/ConsensusPanel";
import FinalResponse from "./components/FinalResponse";
import AnalyticsDashboard from "./components/AnalyticsDashboard";
import {
  getAnalytics,
  getHistory,
  getQuery,
  submitFeedback,
  submitQuery
} from "./services/api";

export default function App() {
  const [result, setResult] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [responseLoading, setResponseLoading] = useState(false);
  const [tab, setTab] = useState("swarm");

  async function refreshData() {
    try {
      const [analyticsData, historyData] = await Promise.all([
        getAnalytics(),
        getHistory()
      ]);
      setAnalytics(analyticsData);
      setHistory(historyData);
    } catch (err) {
      console.error(err);
    }
  }

  useEffect(() => {
    refreshData();
  }, []);

  async function handleSubmit(query) {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const data = await submitQuery(query);
      setResult(data);
      await refreshData();
    } catch (err) {
      setError(
        err?.response?.data?.detail ||
        "Could not complete the swarm workflow. Check that the backend is running."
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleFeedback(queryId, rating, text) {
    await submitFeedback(queryId, rating, text);
    await refreshData();
  }

  async function openHistory(item) {
    setResponseLoading(true);
    setError("");
    try {
      const data = await getQuery(item.id);
      setResult(data);
      setTab("responses");
    } catch (err) {
      setError(err?.response?.data?.detail || "Could not load this swarm run.");
    } finally {
      setResponseLoading(false);
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <div className="eyebrow">COOPERATIVE AI WORKSPACE</div>
          <h1>Swarm Intelligence Framework</h1>
          <p>Cooperative Large Language Models with consensus and feedback analytics.</p>
        </div>

        <div className="status-pill">
          <span className="status-dot" />
          Multi-agent system
        </div>
      </header>

      <nav className="tabs">
        <button className={tab === "swarm" ? "active" : ""} onClick={() => setTab("swarm")}>
          Swarm
        </button>
        <button className={tab === "responses" ? "active" : ""} onClick={() => setTab("responses")}>
          Agent Responses
          {result?.agents?.length > 0 && <span className="tab-count">{result.agents.length}</span>}
        </button>
        <button className={tab === "analytics" ? "active" : ""} onClick={() => setTab("analytics")}>
          Analytics
        </button>
        <button className={tab === "history" ? "active" : ""} onClick={() => setTab("history")}>
          History
        </button>
      </nav>

      <main>
        {tab === "swarm" && (
          <>
            <QueryInput onSubmit={handleSubmit} loading={loading} />

            {error && <div className="error-box">{error}</div>}

            {loading && (
              <div className="processing-card">
                <div className="loader" />
                <div>
                  <strong>Swarm is processing your query...</strong>
                  <p>Plan, draft, critique, refinement, verification, and final synthesis are running in sequence.</p>
                </div>
              </div>
            )}

            {result && (
              <>
                <ConsensusPanel consensus={result.consensus} />

                <FinalResponse result={result} onFeedback={handleFeedback} />

                <button className="secondary-button response-link" onClick={() => setTab("responses")}>
                  View all {result.agents?.length || 0} agent responses
                </button>

                <div className="run-meta">
                  Query ID #{result.query_id} · Total processing time {result.processing_time}s
                </div>
              </>
            )}
          </>
        )}

        {tab === "responses" && (
          <section className="section responses-section">
            <div className="section-heading">
              <div>
                <div className="section-label">FULL SWARM TRACE</div>
                <h2>Every agent response</h2>
                <p className="muted">
                  Inspect the plan, draft, critique, refinement, and final verification separately.
                </p>
              </div>
              {result && <span className="category-tag">{result.category}</span>}
            </div>

            {responseLoading && (
              <div className="processing-card">
                <div className="loader" />
                <strong>Loading agent responses...</strong>
              </div>
            )}

            {!responseLoading && (!result || !result.agents?.length) && (
              <div className="empty-state">
                <strong>No agent responses selected</strong>
                <p>Run a new analysis or choose a completed query from History.</p>
              </div>
            )}

            {!responseLoading && result?.agents?.length > 0 && (
              <>
                <div className="selected-query">
                  <span>QUERY #{result.query_id}</span>
                  <strong>{result.query}</strong>
                </div>
                <div className="agent-grid response-grid">
                  {result.agents.map((agent, index) => (
                    <AgentCard agent={agent} key={`${agent.agent_name}-${index}`} />
                  ))}
                </div>
              </>
            )}
          </section>
        )}

        {tab === "analytics" && (
          <section className="section">
            <div className="section-heading">
              <div>
                <div className="section-label">SYSTEM ANALYTICS</div>
                <h2>System performance</h2>
              </div>
            </div>
            <AnalyticsDashboard data={analytics} />
          </section>
        )}

        {tab === "history" && (
          <section className="section">
            <div className="section-heading">
              <div>
                <div className="section-label">QUERY HISTORY</div>
                <h2>Previous swarm runs</h2>
              </div>
            </div>

            <div className="history-list">
              {history.length === 0 && (
                <div className="empty-state">No queries yet.</div>
              )}

              {history.map((item) => (
                <button
                  className="history-item"
                  key={item.id}
                  onClick={() => openHistory(item)}
                >
                  <span>#{item.id}</span>
                  <strong>{item.query}</strong>
                  <small>
                    {item.category} · consensus {item.consensus_score == null
                      ? "—"
                      : `${Math.round(item.consensus_score * 100)}%`}
                  </small>
                </button>
              ))}
            </div>
          </section>
        )}
      </main>

      <footer>
        Swarm Intelligence Framework · Cooperative AI
      </footer>
    </div>
  );
}
