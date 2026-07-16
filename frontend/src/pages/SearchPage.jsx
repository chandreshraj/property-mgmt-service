import { useState } from 'react';
import { searchTickets } from '../api';

function SearchPage({ setResponse, token }) {
  const [ticketId, setTicketId] = useState('');
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('');
  const [status, setStatus] = useState('');

  const handleSubmit = async () => {
    const params = new URLSearchParams();
    if (ticketId.trim()) params.append('ticketid', ticketId.trim());
    if (query.trim()) params.append('q', query.trim());
    if (category.trim()) params.append('category', category.trim());
    if (status.trim()) params.append('status', status.trim());

    const { payload } = await searchTickets(params, token);
    setResponse(JSON.stringify(payload, null, 2));
  };

  return (
    <section>
      <h2>Search Tickets</h2>
      <div className="form-grid">
        <div className="form-group">
          <label>Ticket ID</label>
          <input value={ticketId} onChange={(event) => setTicketId(event.target.value)} placeholder="ticket UUID" />
        </div>
        <div className="form-group">
          <label>Query</label>
          <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="water leak" />
        </div>
        <div className="form-group">
          <label>Category</label>
          <input value={category} onChange={(event) => setCategory(event.target.value)} placeholder="category" />
        </div>
        <div className="form-group">
          <label>Status</label>
          <input value={status} onChange={(event) => setStatus(event.target.value)} placeholder="status" />
        </div>
      </div>
      <button type="button" onClick={handleSubmit} disabled={!token}>
        Search Tickets
      </button>
    </section>
  );
}

export default SearchPage;
