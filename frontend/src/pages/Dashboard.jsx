import React, { useEffect, useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, Legend, PieChart, Pie, Cell } from 'recharts';
import { Activity, CheckCircle, Clock, AlertTriangle, FileText } from 'lucide-react';

const Dashboard = () => {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://localhost:8000/api/dashboard')
      .then(res => res.json())
      .then(data => {
        setMetrics(data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  if (loading) return <div className="loading-state">Loading dashboard...</div>;
  if (!metrics) return <div className="empty-state">Failed to load dashboard</div>;

  const COLORS = ['#10b981', '#f59e0b', '#ef4444'];
  const pieData = [
    { name: 'Confirmed', value: metrics.confirmed },
    { name: 'Hold', value: metrics.hold },
    { name: 'Rejected', value: metrics.rejected },
  ];

  return (
    <div className="dashboard-page">
      <header className="page-header">
        <h1>Overview</h1>
        <p>AI-driven insights on HCP interactions.</p>
      </header>

      <div className="metric-cards">
        <div className="metric-card">
          <div className="metric-icon"><FileText size={24} /></div>
          <div className="metric-info">
            <span className="metric-value">{metrics.total}</span>
            <span className="metric-label">Total Interactions</span>
          </div>
        </div>
        <div className="metric-card confirmed">
          <div className="metric-icon"><CheckCircle size={24} /></div>
          <div className="metric-info">
            <span className="metric-value">{metrics.confirmed}</span>
            <span className="metric-label">Confirmed</span>
          </div>
        </div>
        <div className="metric-card hold">
          <div className="metric-icon"><Clock size={24} /></div>
          <div className="metric-info">
            <span className="metric-value">{metrics.hold}</span>
            <span className="metric-label">On Hold</span>
          </div>
        </div>
        <div className="metric-card overdue">
          <div className="metric-icon"><AlertTriangle size={24} /></div>
          <div className="metric-info">
            <span className="metric-value">{metrics.overdue}</span>
            <span className="metric-label">Overdue Follow-ups</span>
          </div>
        </div>
      </div>

      <div className="charts-grid">
        <div className="chart-card">
          <h3>Interactions Over Time</h3>
          <div className="chart-container">
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={metrics.chartData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                <XAxis dataKey="date" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
                <Line type="monotone" dataKey="count" stroke="#2563eb" strokeWidth={3} dot={{r: 4, strokeWidth: 2}} activeDot={{r: 6}} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="chart-card">
          <h3>Status Breakdown</h3>
          <div className="chart-container">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={100}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend verticalAlign="bottom" height={36}/>
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
