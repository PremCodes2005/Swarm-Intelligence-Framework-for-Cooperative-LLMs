import { useState } from "react";

const examples = [
  "What are the advantages and disadvantages of cloud computing?",
  "Explain supervised and unsupervised learning.",
  "What is the role of Big Data in healthcare?",
  "Explain how blockchain works.",
  "What are the ethical challenges associated with artificial intelligence?"
];

export default function QueryInput({ onSubmit, loading }) {
  const [query, setQuery] = useState("");

  function handleSubmit(event) {
    event.preventDefault();
    if (query.trim()) {
      onSubmit(query.trim());
    }
  }

  return (
    <form className="query-card" onSubmit={handleSubmit}>
      <div className="section-label">ASK THE SWARM</div>
      <h2>Submit a problem for cooperative analysis</h2>
      <p className="muted">
        Planner, Reasoner, Critic, Refiner and Verifier collaborate before the final answer is generated.
      </p>

      <textarea
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        placeholder="Ask a question..."
        rows={5}
        disabled={loading}
      />

      <div className="example-row">
        {examples.slice(0, 3).map((example) => (
          <button
            type="button"
            className="example-chip"
            key={example}
            onClick={() => setQuery(example)}
            disabled={loading}
          >
            {example}
          </button>
        ))}
      </div>

      <button className="primary-button" disabled={loading || !query.trim()}>
        {loading ? "Running swarm..." : "Run cooperative analysis"}
      </button>
    </form>
  );
}
