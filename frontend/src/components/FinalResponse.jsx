import { useState } from "react";

export default function FinalResponse({ result, onFeedback }) {
  const [text, setText] = useState("");
  const [sent, setSent] = useState(false);

  async function feedback(rating) {
    await onFeedback(result.query_id, rating, text);
    setSent(true);
  }

  return (
    <section className="final-card">
      <div className="section-label">FINAL SYNTHESIS</div>
      <h2>Optimized response</h2>

      <div className="final-response">
        {result.final_response}
      </div>

      <div className="feedback">
        <h3>Was this answer helpful?</h3>
        <textarea
          value={text}
          onChange={(event) => setText(event.target.value)}
          placeholder="Optional feedback..."
          rows={3}
        />

        <div className="feedback-buttons">
          <button onClick={() => feedback(1)} disabled={sent}>Helpful</button>
          <button onClick={() => feedback(0)} disabled={sent}>Not helpful</button>
        </div>

        {sent && <p className="success">Feedback saved. Thank you.</p>}
      </div>
    </section>
  );
}
