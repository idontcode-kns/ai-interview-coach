import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";

export default function TrendChart({ trends }) {
  if (!trends || trends.length < 2) {
    return <p className="trend-empty">Complete at least 2 sessions to see your trend.</p>;
  }

  const data = trends.map((t, i) => ({
    session: `#${i + 1}`,
    Clarity: t.clarity_score,
    Pace: t.pace_score,
    Confidence: t.confidence_score,
  }));

  return (
    <div className="trend-chart">
      <h3>Progress Across Sessions</h3>
      <ResponsiveContainer width="100%" height={260}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="session" />
          <YAxis domain={[0, 10]} />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="Clarity" stroke="#4f46e5" strokeWidth={2} />
          <Line type="monotone" dataKey="Pace" stroke="#059669" strokeWidth={2} />
          <Line type="monotone" dataKey="Confidence" stroke="#dc2626" strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
