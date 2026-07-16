import { useState, useEffect, useMemo } from 'react';
import { getAllTickets } from '../api';

const STATUS_META = {
  PROCESSING:       { color: '#6366f1', bg: 'rgba(99,102,241,0.12)',  label: 'Processing',        icon: '⏳' },
  OPEN:             { color: '#f59e0b', bg: 'rgba(245,158,11,0.12)',  label: 'Open',              icon: '📬' },
  ASSIGNED:         { color: '#3b82f6', bg: 'rgba(59,130,246,0.12)',  label: 'Assigned',          icon: '👷' },
  IN_PROGRESS:      { color: '#8b5cf6', bg: 'rgba(139,92,246,0.12)', label: 'In Progress',       icon: '🔧' },
  WAITING_FOR_PARTS:{ color: '#f97316', bg: 'rgba(249,115,22,0.12)', label: 'Waiting for Parts', icon: '📦' },
  COMPLETED:        { color: '#10b981', bg: 'rgba(16,185,129,0.12)', label: 'Completed',         icon: '✅' },
  CLOSED:           { color: '#64748b', bg: 'rgba(100,116,139,0.12)', label: 'Closed',            icon: '🔒' },
};

const PRIORITY_META = {
  HIGH:   { color: '#ef4444', label: 'High' },
  MEDIUM: { color: '#f59e0b', label: 'Medium' },
  LOW:    { color: '#10b981', label: 'Low' },
};

const ALL_STATUSES = ['ALL', ...Object.keys(STATUS_META)];

function StatusBadge({ status }) {
  const meta = STATUS_META[status] || { color: '#64748b', bg: 'rgba(100,116,139,0.12)', label: status, icon: '•' };
  return (
    <span className="ticket-status-badge" style={{ color: meta.color, background: meta.bg }}>
      {meta.icon} {meta.label}
    </span>
  );
}

function PriorityDot({ priority }) {
  if (!priority) return null;
  const meta = PRIORITY_META[priority?.toUpperCase()] || { color: '#94a3b8', label: priority };
  return (
    <span className="priority-dot" style={{ background: meta.color }} title={meta.label} />
  );
}

function StatCard({ label, value, icon, color }) {
  return (
    <div className="admin-stat-card" style={{ borderTopColor: color }}>
      <span className="admin-stat-icon">{icon}</span>
      <span className="admin-stat-value">{value}</span>
      <span className="admin-stat-label">{label}</span>
    </div>
  );
}

function AdminTicketsPage({ token }) {
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [sortBy, setSortBy] = useState('newest');

  const fetchTickets = async () => {
    setLoading(true);
    setError('');
    const { status, payload } = await getAllTickets(token);
    setLoading(false);
    if (status === 200 && Array.isArray(payload)) {
      setTickets(payload);
    } else {
      setError(payload?.detail || 'Failed to load tickets.');
    }
  };

  useEffect(() => { fetchTickets(); }, [token]);

  // Stats
  const stats = useMemo(() => {
    const total = tickets.length;
    const open = tickets.filter(t => ['OPEN', 'PROCESSING'].includes(t.status)).length;
    const inProgress = tickets.filter(t => ['ASSIGNED', 'IN_PROGRESS', 'WAITING_FOR_PARTS'].includes(t.status)).length;
    const closed = tickets.filter(t => ['COMPLETED', 'CLOSED'].includes(t.status)).length;
    return { total, open, inProgress, closed };
  }, [tickets]);

  // Filter + sort
  const filtered = useMemo(() => {
    let list = tickets;
    if (statusFilter !== 'ALL') list = list.filter(t => t.status === statusFilter);
    if (search.trim()) {
      const q = search.toLowerCase();
      list = list.filter(t =>
        t.title.toLowerCase().includes(q) ||
        t.description.toLowerCase().includes(q) ||
        t.id.toLowerCase().includes(q) ||
        (t.category || '').toLowerCase().includes(q)
      );
    }
    if (sortBy === 'newest') list = [...list].sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
    if (sortBy === 'oldest') list = [...list].sort((a, b) => new Date(a.created_at) - new Date(b.created_at));
    if (sortBy === 'status') list = [...list].sort((a, b) => a.status.localeCompare(b.status));
    if (sortBy === 'priority') {
      const order = { HIGH: 0, MEDIUM: 1, LOW: 2 };
      list = [...list].sort((a, b) => (order[a.priority?.toUpperCase()] ?? 9) - (order[b.priority?.toUpperCase()] ?? 9));
    }
    return list;
  }, [tickets, statusFilter, search, sortBy]);

  const fmt = (iso) => {
    if (!iso) return '—';
    return new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });
  };

  return (
    <section className="admin-tickets-page">
      {/* Header */}
      <div className="admin-page-header">
        <div>
          <h2 className="admin-page-title">
            <span className="admin-page-icon">⚙️</span>
            All Tickets
          </h2>
          <p className="admin-page-sub">Full platform view — every ticket across all tenants</p>
        </div>
        <button id="admin-refresh-btn" type="button" className="admin-refresh-btn" onClick={fetchTickets} disabled={loading}>
          {loading ? <><span className="btn-spinner" /> Refreshing…</> : '↻ Refresh'}
        </button>
      </div>

      {/* Stats row */}
      <div className="admin-stats-row">
        <StatCard label="Total" value={stats.total} icon="🎫" color="#6366f1" />
        <StatCard label="Open" value={stats.open} icon="📬" color="#f59e0b" />
        <StatCard label="In Progress" value={stats.inProgress} icon="🔧" color="#8b5cf6" />
        <StatCard label="Resolved" value={stats.closed} icon="✅" color="#10b981" />
      </div>

      {/* Controls */}
      <div className="admin-controls">
        <div className="admin-search-wrap">
          <span className="admin-search-icon">🔍</span>
          <input
            id="admin-ticket-search"
            className="admin-search-input"
            type="search"
            placeholder="Search by title, description, category, ID…"
            value={search}
            onChange={e => setSearch(e.target.value)}
          />
        </div>

        <div className="admin-filter-row">
          <div className="admin-filter-group">
            <label htmlFor="status-filter">Status</label>
            <select
              id="status-filter"
              className="admin-select"
              value={statusFilter}
              onChange={e => setStatusFilter(e.target.value)}
            >
              {ALL_STATUSES.map(s => (
                <option key={s} value={s}>
                  {s === 'ALL' ? 'All Statuses' : (STATUS_META[s]?.label || s)}
                </option>
              ))}
            </select>
          </div>

          <div className="admin-filter-group">
            <label htmlFor="sort-by">Sort by</label>
            <select
              id="sort-by"
              className="admin-select"
              value={sortBy}
              onChange={e => setSortBy(e.target.value)}
            >
              <option value="newest">Newest first</option>
              <option value="oldest">Oldest first</option>
              <option value="status">Status</option>
              <option value="priority">Priority</option>
            </select>
          </div>
        </div>
      </div>

      {/* Error */}
      {error && <div className="vendor-error" role="alert">⚠ {error}</div>}

      {/* Ticket count */}
      {!loading && tickets.length > 0 && (
        <div className="admin-list-meta" style={{ marginBottom: '16px', color: '#64748b', fontSize: '0.9rem' }}>
          Showing {filtered.length} of {tickets.length} ticket{tickets.length !== 1 ? 's' : ''}
        </div>
      )}

      {/* Ticket list */}
      {loading && !tickets.length ? (
        <div className="vendor-loading">
          <div className="vendor-spinner" />
          <p>Loading tickets…</p>
        </div>
      ) : filtered.length === 0 ? (
        <div className="admin-empty">
          <span>🗂</span>
          <p>{tickets.length === 0 ? 'No tickets yet.' : 'No tickets match your filters.'}</p>
        </div>
      ) : (
        <div className="table-container">
          <table className="admin-tickets-table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Description</th>
                <th>Status</th>
                <th>Category</th>
                <th>Priority</th>
                <th>Tenant ID</th>
                <th>Vendor ID</th>
                <th>Images</th>
                <th>Created</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((ticket) => (
                <tr key={ticket.id}>
                  <td className="ticket-title-cell">
                    <strong>{ticket.title}</strong>
                  </td>
                  <td className="ticket-desc-cell">
                    <span className="desc-preview">{ticket.description.substring(0, 50)}{ticket.description.length > 50 ? '...' : ''}</span>
                  </td>
                  <td>
                    <StatusBadge status={ticket.status} />
                  </td>
                  <td>{ticket.category || '—'}</td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                      <PriorityDot priority={ticket.priority} />
                      <span className={`priority-badge priority-${ticket.priority?.toLowerCase()}`}>
                        {ticket.priority || 'N/A'}
                      </span>
                    </div>
                  </td>
                  <td className="tenant-id-cell">
                    <code>{ticket.tenant_id?.substring(0, 8)}</code>
                  </td>
                  <td className="vendor-id-cell">
                    {ticket.vendor_id ? <code>{ticket.vendor_id.substring(0, 8)}</code> : '—'}
                  </td>
                  <td>
                    {ticket.images?.length > 0 ? (
                      <div className="table-images">
                        {ticket.images.map((img, i) => (
                          <img key={i} src={img.image_url} alt={`Attachment ${i + 1}`} className="table-thumb" title={`Image ${i + 1}`} />
                        ))}
                      </div>
                    ) : (
                      '—'
                    )}
                  </td>
                  <td className="ticket-date-cell">{fmt(ticket.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

export default AdminTicketsPage;
