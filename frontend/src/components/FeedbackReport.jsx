function ScoreBar({ label, value }) {
  return (
    <div className="score-row">
      <span className="score-label">{label}</span>
      <div className="score-track">
        <div className="score-fill" style={{ width: `${value * 10}%` }} />
      </div>
      <span className="score-value">{value}/10</span>
    </div>
  );
}

export default function FeedbackReport({ feedback }) {
  if (!feedback) return null;
  const { structured_feedback: sf, llm_provider_used, prosody } = feedback;

  return (
    <div className="feedback-report">
      <h3>Feedback</h3>
      <ScoreBar label="Clarity" value={feedback.clarity_score} />
      <ScoreBar label="Pace" value={feedback.pace_score} />
      <ScoreBar label="Confidence" value={feedback.confidence_score} />

      <div className="metrics-row">
        <span>{prosody.wpm} wpm</span>
        <span>{prosody.filler_count} filler words</span>
        <span>{prosody.pause_count} pauses</span>
      </div>

      {sf.strengths?.length > 0 && (
        <>
          <h4>Strengths</h4>
          <ul>{sf.strengths.map((s, i) => <li key={i}>{s}</li>)}</ul>
        </>
      )}

      {sf.improvements?.length > 0 && (
        <>
          <h4>To improve</h4>
          <ul>{sf.improvements.map((s, i) => <li key={i}>{s}</li>)}</ul>
        </>
      )}

      {sf.trend_note && <p className="trend-note">📈 {sf.trend_note}</p>}

      <p className="provider-badge">generated via {llm_provider_used}</p>
    </div>
  );
}
