export default function ConsensusPanel({ consensus }) {
  if (!consensus) return null;

  return (
    <section className="consensus-card">
      <div>
        <div className="section-label">CONSENSUS ENGINE</div>
        <h2>Collective decision</h2>
        <p className="muted">
          The final synthesis uses evaluated outputs rather than blindly selecting the longest response.
        </p>
      </div>

      <div className="consensus-grid">
        <div className="big-score">
          <strong>{Math.round(consensus.score * 100)}%</strong>
          <span>Consensus</span>
        </div>

        <div className="metric-box">
          <span>Verifier confidence</span>
          <strong>{Math.round(consensus.verifier_confidence * 100)}%</strong>
        </div>

        <div className="metric-box">
          <span>Selected baseline</span>
          <strong>{consensus.selected_agent}</strong>
        </div>
      </div>

      {consensus.rankings && (
        <div className="ranking-list">
          {consensus.rankings.map((item, index) => (
            <div className="ranking-row" key={item.agent}>
              <span>#{index + 1} {item.agent}</span>
              <span>{Math.round(item.score * 100)}%</span>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
