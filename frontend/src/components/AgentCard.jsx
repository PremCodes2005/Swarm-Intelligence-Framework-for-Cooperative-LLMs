const descriptions = {
  planner: "Breaks the problem into a logical plan.",
  reasoner: "Independently develops a solution.",
  critic: "Finds weaknesses, omissions and contradictions.",
  refiner: "Rebuilds the draft using the critic's findings.",
  verifier: "Checks quality and assigns confidence."
};

export default function AgentCard({ agent }) {
  const score = agent.score == null ? null : Math.round(agent.score * 100);

  return (
    <div className="agent-card">
      <div className="agent-header">
        <div>
          <span className="agent-name">{agent.agent_name}</span>
          <p className="agent-description">
            {descriptions[agent.agent_name] || "Specialized swarm agent."}
          </p>
        </div>
        {score !== null && <div className="score-badge">{score}%</div>}
      </div>

      <div className="agent-meta">
        <span>{agent.response_time}s</span>
        <span>response time</span>
      </div>

      <div className="agent-response">
        {agent.response}
      </div>

      {agent.evaluation && (
        <div className="mini-metrics">
          <span>Correctness {(agent.evaluation.correctness * 100).toFixed(0)}%</span>
          <span>Relevance {(agent.evaluation.relevance * 100).toFixed(0)}%</span>
          <span>Completeness {(agent.evaluation.completeness * 100).toFixed(0)}%</span>
        </div>
      )}
    </div>
  );
}
