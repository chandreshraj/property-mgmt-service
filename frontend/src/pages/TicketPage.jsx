import { useEffect, useState } from 'react';
import { createTicket, listTickets } from '../api';

function decodeTokenClaim(token, claim) {
  try {
    return JSON.parse(atob(token.split('.')[1]))?.[claim] || '';
  } catch {
    return '';
  }
}

function TicketPage({ setResponse, token }) {
  const tenantId = decodeTokenClaim(token, 'sub');
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [imageFiles, setImageFiles] = useState([]);
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(false);
  const [tab, setTab] = useState('create');

  useEffect(() => {
    if (!token || !tenantId) return;
    if (tab !== 'my-tickets') return;

    const loadTickets = async () => {
      setLoading(true);
      try {
        const { payload } = await listTickets(token);
        setTickets(payload?.items || []);
      } catch (error) {
        setResponse('Unable to load tickets.');
      } finally {
        setLoading(false);
      }
    };

    loadTickets();
  }, [token, tenantId, tab, setResponse]);

  const handleFileChange = (event) => {
    setImageFiles(Array.from(event.target.files || []));
  };

  const encodeImages = async (files) => {
    return await Promise.all(
      files.map(
        (file) =>
          new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = () => {
              const base64 = reader.result?.toString() || '';
              resolve({
                filename: file.name,
                content_type: file.type || 'application/octet-stream',
                data: base64.split(',')[1] || '',
              });
            };
            reader.onerror = reject;
            reader.readAsDataURL(file);
          }),
      ),
    );
  };

  const handleSubmit = async () => {
    const images = imageFiles.length ? await encodeImages(imageFiles) : [];
    const { payload } = await createTicket(
      {
        tenant_id: tenantId,
        title,
        description,
        images,
      },
      token,
    );

    setResponse(JSON.stringify(payload, null, 2));
    setTitle('');
    setDescription('');
    setImageFiles([]);
  };

  return (
    <>
      <div className="tab-controls" style={{ marginBottom: '1rem' }}>
        <button
          type="button"
          className={`secondary-button ${tab === 'create' ? 'active' : ''}`}
          onClick={() => setTab('create')}
        >
          Create Ticket
        </button>
        <button
          type="button"
          className={`secondary-button ${tab === 'my-tickets' ? 'active' : ''}`}
          onClick={() => setTab('my-tickets')}
        >
          My Tickets
        </button>
      </div>

      {tab === 'create' && (
        <section>
          <h2>Create Ticket</h2>
          <div className="form-grid">
            <div className="form-group">
              <label>Title</label>
              <input value={title} onChange={(event) => setTitle(event.target.value)} placeholder="Issue title" />
            </div>
            <div className="form-group full-width">
              <label>Description</label>
              <textarea value={description} onChange={(event) => setDescription(event.target.value)} placeholder="Describe the issue..." rows="4" />
            </div>
            <div className="form-group full-width">
              <label>Attachments</label>
              <input type="file" accept="image/*" multiple onChange={handleFileChange} />
              {imageFiles.length > 0 && (
                <p>{imageFiles.length} file{imageFiles.length > 1 ? 's' : ''} selected</p>
              )}
            </div>
          </div>
          <button type="button" onClick={handleSubmit} disabled={!token || !tenantId}>
            Create Ticket
          </button>
        </section>
      )}

      {tab === 'my-tickets' && (
        <section>
          <h2>My Tickets</h2>
          {loading ? (
            <p>Loading tickets…</p>
          ) : tickets.length === 0 ? (
            <p>No tickets found.</p>
          ) : (
            <div className="table-container">
              <table className="tickets-table">
                <thead>
                  <tr>
                    <th>Title</th>
                    <th>Status</th>
                    <th>Category</th>
                    <th>Priority</th>
                    <th>Assigned</th>
                    <th>Images</th>
                    <th>Created</th>
                  </tr>
                </thead>
                <tbody>
                  {tickets.map((ticket) => (
                    <tr key={ticket.id}>
                      <td className="ticket-title-cell">
                        <strong>{ticket.title}</strong>
                      </td>
                      <td>
                        <span className={`status-badge status-${ticket.status?.toLowerCase()}`}>{ticket.status}</span>
                      </td>
                      <td>{ticket.category || '—'}</td>
                      <td>
                        <span className={`priority-badge priority-${ticket.priority?.toLowerCase()}`}>{ticket.priority || 'N/A'}</span>
                      </td>
                      <td>{ticket.vendor_id ? '✓ Yes' : '—'}</td>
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
                      <td className="ticket-date-cell">{new Date(ticket.created_at).toLocaleDateString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}
    </>
  );
}

export default TicketPage;
