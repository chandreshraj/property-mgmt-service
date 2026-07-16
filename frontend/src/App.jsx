import { BrowserRouter, NavLink, Route, Routes } from 'react-router-dom';
import { useState, useMemo } from 'react';
import AuthPage from './pages/AuthPage';
import TenantPage from './pages/TenantPage';
import TicketPage from './pages/TicketPage';
import SearchPage from './pages/SearchPage';
import VendorProfilePage from './pages/VendorProfilePage';
import AdminTicketsPage from './pages/AdminTicketsPage';
import ResponsePanel from './components/ResponsePanel';

/** Safely decode a JWT claim without a library. */
function decodeTokenClaim(token, claim) {
  try {
    const payload = JSON.parse(atob(token.split('.')[1]));
    return payload[claim] || null;
  } catch {
    return null;
  }
}

function App() {
  const [response, setResponse] = useState('Use the form to interact with the backend.');
  const [token, setToken] = useState(localStorage.getItem('property-service-token') || '');

  const role = useMemo(() => (token ? decodeTokenClaim(token, 'role') : null), [token]);
  const userId = useMemo(() => (token ? decodeTokenClaim(token, 'sub') : null), [token]);
  const isVendor = role === 'VENDOR';
  const isAdmin = role === 'ADMIN';
  const isTenant = role === 'TENANT';

  const saveToken = (newToken) => {
    localStorage.setItem('property-service-token', newToken);
    setToken(newToken);
  };

  const clearToken = () => {
    localStorage.removeItem('property-service-token');
    setToken('');
    setResponse('Logged out.');
  };

  // When not logged in, render the auth landing page full-screen (no app shell)
  if (!token) {
    return (
      <BrowserRouter>
        <Routes>
          <Route path="*" element={<AuthPage setResponse={setResponse} saveToken={saveToken} />} />
        </Routes>
      </BrowserRouter>
    );
  }

  return (
    <BrowserRouter>
      <div className="app-shell">
        <header className="app-header">
          <div>
            <h1>🏢 PropManage</h1>
            <p>Property management platform — tenants, vendors, and admins in one place.</p>
          </div>
          <div className="auth-status">
            <span className="status-active">
              {role && <span className="role-badge">{role}</span>}
              Authenticated
            </span>
            <button type="button" className="secondary-button" onClick={clearToken}>
              Logout
            </button>
          </div>
        </header>

        <nav className="tabs">
          {isAdmin && (
            <NavLink className={({ isActive }) => (isActive ? 'tab-button active' : 'tab-button')} to="/tenant">
              Tenant
            </NavLink>
          )}
          <NavLink className={({ isActive }) => (isActive ? 'tab-button active' : 'tab-button')} to="/ticket">
            Ticket
          </NavLink>
          <NavLink className={({ isActive }) => (isActive ? 'tab-button active' : 'tab-button')} to="/search">
            Search
          </NavLink>
          {isVendor && (
            <NavLink className={({ isActive }) => (isActive ? 'tab-button active' : 'tab-button')} to="/vendor-profile">
              My Profile
            </NavLink>
          )}
          {isAdmin && (
            <NavLink className={({ isActive }) => (isActive ? 'tab-button active' : 'tab-button')} to="/admin/tickets">
              All Tickets
            </NavLink>
          )}
        </nav>

        <main className="card">
          <Routes>
            <Route path="/tenant" element={<TenantPage setResponse={setResponse} token={token} role={role} />} />
            <Route path="/ticket" element={<TicketPage setResponse={setResponse} token={token} />} />
            <Route path="/search" element={<SearchPage setResponse={setResponse} token={token} />} />
            <Route path="/vendor-profile" element={<VendorProfilePage setResponse={setResponse} token={token} />} />
            <Route path="/admin/tickets" element={<AdminTicketsPage token={token} />} />
            <Route path="*" element={isAdmin ? <TenantPage setResponse={setResponse} token={token} role={role} /> : <TicketPage setResponse={setResponse} token={token} />} />
          </Routes>
        </main>

        <aside className="output-panel">
          <ResponsePanel content={response} />
        </aside>
      </div>
    </BrowserRouter>
  );
}

export default App;

