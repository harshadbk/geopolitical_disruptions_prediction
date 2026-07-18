import { useEffect, useState } from 'react';

const API_URL = 'http://localhost:8000';

function App() {
  const [dashboard, setDashboard] = useState(null);
  const [predictions, setPredictions] = useState(null);
  const [summary, setSummary] = useState(null);
  const [news, setNews] = useState([]);
  const [form, setForm] = useState({
    title: '',
    description: '',
    content: '',
    author: 'Demo User',
    source: 'Manual Input',
  });
  const [loading, setLoading] = useState(false);

  const fetchData = async () => {
    const [dashRes, predRes, summaryRes, newsRes] = await Promise.all([
      fetch(`${API_URL}/dashboard`),
      fetch(`${API_URL}/predictions`),
      fetch(`${API_URL}/summary`),
      fetch(`${API_URL}/news/latest`),
    ]);

    setDashboard(await dashRes.json());
    setPredictions(await predRes.json());
    setSummary(await summaryRes.json());
    setNews(await newsRes.json());
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    const response = await fetch(`${API_URL}/news/demo`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form),
    });
    const data = await response.json();
    setLoading(false);
    setForm({ title: '', description: '', content: '', author: 'Demo User', source: 'Manual Input' });
    await fetchData();
    alert(`Analysis complete for ${data.title}`);
  };

  return (
    <div style={{ fontFamily: 'Arial, sans-serif', background: '#071220', color: '#f4f6fb', minHeight: '100vh', padding: 24 }}>
      <h1 style={{ marginBottom: 8 }}>Geopolitical Risk Intelligence Dashboard</h1>
      <p style={{ color: '#8fb2d8', marginTop: 0 }}>Monitor oil, energy, shipping, and natural resource risk from multiple countries.</p>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 16, marginBottom: 24 }}>
        <Card title="Overall Risk" value={dashboard?.overall_risk ?? 0} />
        <Card title="High-Risk News" value={dashboard?.high_risk_news ?? 0} />
        <Card title="Average Confidence" value={dashboard?.average_confidence ?? 0} />
        <Card title="Highest Risk Country" value={dashboard?.highest_risk_country ?? 'N/A'} />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 0.8fr', gap: 20, marginBottom: 24 }}>
        <section style={{ background: '#10233c', borderRadius: 12, padding: 16 }}>
          <h2>Latest Energy & Resource News</h2>
          <div style={{ display: 'grid', gap: 12 }}>
            {news.map((item, index) => (
              <div key={index} style={{ border: '1px solid #2d4a6f', borderRadius: 10, padding: 12 }}>
                <div style={{ fontSize: 12, color: '#7dd3fc' }}>{item.source || 'News Source'}</div>
                <h3 style={{ margin: '6px 0' }}>{item.title}</h3>
                <p style={{ color: '#d6e3f5', margin: '6px 0' }}>{item.description}</p>
                <div style={{ fontSize: 13, color: '#8fd6c8' }}>
                  India risk: {item.predictions?.india_import_risk ?? 0}% • Supply disruption: {item.predictions?.supply_disruption_probability ?? 0}%
                </div>
              </div>
            ))}
          </div>
        </section>

        <section style={{ background: '#10233c', borderRadius: 12, padding: 16 }}>
          <h2>Demo News Adder</h2>
          <form onSubmit={handleSubmit} style={{ display: 'grid', gap: 10 }}>
            <input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} placeholder="News title" required style={inputStyle} />
            <input value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} placeholder="Short description" required style={inputStyle} />
            <textarea value={form.content} onChange={(e) => setForm({ ...form, content: e.target.value })} placeholder="Article content" rows={5} required style={{ ...inputStyle, minHeight: 100 }} />
            <button type="submit" style={{ background: '#2b7fff', color: 'white', border: 'none', padding: '10px 14px', borderRadius: 8, cursor: 'pointer' }}>
              {loading ? 'Analyzing...' : 'Analyze Demo News'}
            </button>
          </form>

          <div style={{ marginTop: 18 }}>
            <h3>Executive Summary</h3>
            <p>{summary?.executive_alert || 'No summary available'}</p>
          </div>

          <div style={{ marginTop: 16 }}>
            <h3>Predictions</h3>
            <ul>
              <li>Supply disruption: {predictions?.supply_disruption_probability ?? 0}%</li>
              <li>Oil price increase: {predictions?.oil_price_probability ?? 0}%</li>
              <li>Shipping delay: {predictions?.shipping_delay_probability ?? 0}%</li>
              <li>India import risk: {predictions?.india_import_risk ?? 0}%</li>
            </ul>
          </div>
        </section>
      </div>
    </div>
  );
}

function Card({ title, value }) {
  return (
    <div style={{ background: '#10233c', borderRadius: 12, padding: 16 }}>
      <div style={{ color: '#8fb2d8', fontSize: 13 }}>{title}</div>
      <div style={{ fontSize: 24, fontWeight: 700, marginTop: 6 }}>{value}</div>
    </div>
  );
}

const inputStyle = {
  padding: '10px 12px',
  borderRadius: 8,
  border: '1px solid #2d4a6f',
  background: '#071220',
  color: 'white',
};

export default App;
