import { useEffect, useState } from 'react';
import { createTenant, getTenants } from '../api';

function TenantPage({ setResponse, token, role }) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [tenants, setTenants] = useState([]);
  const [loading, setLoading] = useState(false);
  const isAdmin = role === 'ADMIN';

  useEffect(() => {
    if (!isAdmin || !token) {
      return;
    }

    const loadTenants = async () => {
      setLoading(true);
      try {
        const { payload } = await getTenants(token);
        setTenants(payload || []);
      } catch (error) {
        setResponse('Unable to load tenants.');
      } finally {
        setLoading(false);
      }
    };

    loadTenants();
  }, [isAdmin, token, setResponse]);

  const handleSubmit = async () => {
    const { payload } = await createTenant(name, email, token);
    setResponse(JSON.stringify(payload, null, 2));
    setName('');
    setEmail('');
    if (isAdmin) {
      setTenants((prev) => [...prev, payload]);
    }
  };

  if (!isAdmin) {
    return (
      <section>
        <h2>Tenant Access</h2>
        <p>This section is only available to administrators.</p>
      </section>
    );
  }

  return (
    <section>
      <h2>Tenant Management</h2>
      <div className="form-grid">
        <div className="form-group">
          <label>Name</label>
          <input value={name} onChange={(event) => setName(event.target.value)} placeholder="Tenant name" />
        </div>
        <div className="form-group">
          <label>Email</label>
          <input value={email} onChange={(event) => setEmail(event.target.value)} placeholder="tenant@example.com" type="email" />
        </div>
      </div>
      <button type="button" onClick={handleSubmit} disabled={!name || !email}>
        Create Tenant
      </button>

      <div className="tenant-list">
        <h3>All Tenants</h3>
        {loading ? (
          <p>Loading tenants…</p>
        ) : tenants.length === 0 ? (
          <p>No tenants found.</p>
        ) : (
          <ul>
            {tenants.map((tenant) => (
              <li key={tenant.id}>
                {tenant.name} — {tenant.email}
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  );
}

export default TenantPage;
