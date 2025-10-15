import { useState, useEffect } from 'react';
import { Activity } from 'lucide-react';
import { getSystemStats } from '../api/client';

function SystemMonitor() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadStats = async () => {
    try {
      const data = await getSystemStats();
      setStats(data);
    } catch (error) {
      console.error('Failed to load stats:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadStats();
    const interval = setInterval(loadStats, 5000); // Refresh every 5s
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="card">
        <h2>System Status</h2>
        <div className="loading">Loading...</div>
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="card">
        <h2>System Status</h2>
        <div className="error">Failed to load system stats</div>
      </div>
    );
  }

  const systemStats = stats.stats || {};
  const nodes = stats.nodes || [];

  return (
    <div className="card">
      <div className="card-header">
        <h2>System Status</h2>
        <Activity size={20} className="pulse" />
      </div>

      <div className="stats-grid">
        <div className="stat-box">
          <div className="stat-value">{systemStats.total_files || 0}</div>
          <div className="stat-label">Total Files</div>
        </div>
        <div className="stat-box">
          <div className="stat-value">{systemStats.total_chunks || 0}</div>
          <div className="stat-label">Total Chunks</div>
        </div>
        <div className="stat-box">
          <div className="stat-value">{systemStats.online_nodes || 0}</div>
          <div className="stat-label">Online Nodes</div>
        </div>
        <div className="stat-box">
          <div className="stat-value">{systemStats.total_nodes || 0}</div>
          <div className="stat-label">Total Nodes</div>
        </div>
      </div>

      <div className="nodes-section">
        <h3>Storage Nodes</h3>
        <div className="nodes-list">
          {nodes.map((node) => (
            <div key={node.node_id} className="node-item">
              <div className="node-header">
                <span className="node-name">{node.node_id}</span>
                <span className={`node-status ${node.status.toLowerCase()}`}>
                  {node.status}
                </span>
              </div>
              <div className="node-details">
                <div className="node-detail">
                  <span>Storage:</span>
                  <span>{node.storage_used_gb?.toFixed(2) || 0} GB</span>
                </div>
                <div className="node-detail">
                  <span>Chunks:</span>
                  <span>{node.chunk_count || 0}</span>
                </div>
              </div>
              <div className="node-address">{node.address}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default SystemMonitor;
