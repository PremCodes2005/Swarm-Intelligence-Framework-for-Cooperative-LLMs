import {
  BarChart,
  Bar,
  CartesianGrid,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";

export default function AnalyticsDashboard({ data }) {
  if (!data) {
    return (
      <div className="empty-state">
        Submit a few queries to populate the analytics dashboard.
      </div>
    );
  }

  return (
    <div className="analytics">
      <div className="stat-grid">
        <div className="stat-card">
          <span>Total queries</span>
          <strong>{data.summary.total_queries}</strong>
        </div>
        <div className="stat-card">
          <span>Avg response time</span>
          <strong>{data.summary.average_response_time}s</strong>
        </div>
        <div className="stat-card">
          <span>Avg agent score</span>
          <strong>{Math.round(data.summary.average_agent_score * 100)}%</strong>
        </div>
        <div className="stat-card">
          <span>Avg consensus</span>
          <strong>{Math.round(data.summary.average_consensus_score * 100)}%</strong>
        </div>
      </div>

      <div className="chart-grid">
        <div className="chart-card">
          <h3>Agent performance</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={data.agent_stats}>
              <CartesianGrid stroke="#dbeafe" strokeDasharray="3 3" />
              <XAxis dataKey="agent" />
              <YAxis domain={[0, 1]} />
              <Tooltip />
              <Bar dataKey="average_score" fill="#1463ff" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-card">
          <h3>Feedback</h3>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie
                data={data.feedback}
                dataKey="value"
                nameKey="name"
                cx="50%"
                cy="50%"
                outerRadius={90}
                label
              >
                {data.feedback.map((entry) => (
                  <Cell key={entry.name} fill={entry.name === "Helpful" ? "#1463ff" : "#0b1220"} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="chart-card wide">
          <h3>Consensus trend</h3>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={data.trend}>
              <CartesianGrid stroke="#dbeafe" strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis domain={[0, 1]} />
              <Tooltip />
              <Line type="monotone" dataKey="score" stroke="#1463ff" strokeWidth={3} dot={{ fill: "#0b1220" }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
