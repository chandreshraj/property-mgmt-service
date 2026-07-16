import { useState } from 'react';
import { login, register } from '../api';

const ROLES = [
  { value: 'TENANT', label: 'Tenant', icon: '🏠', desc: 'File and track maintenance requests' },
  { value: 'VENDOR', label: 'Vendor', icon: '🔧', desc: 'Manage service assignments & profile' },
  { value: 'ADMIN', label: 'Admin', icon: '⚙️', desc: 'Full platform access & oversight' },
];

function AuthPage({ setResponse, saveToken }) {
  const [tab, setTab] = useState('login'); // 'login' | 'register'
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const [loginForm, setLoginForm] = useState({ email: '', password: '' });
  const [regForm, setRegForm] = useState({ email: '', password: '', role: 'TENANT' });

  const handleLoginChange = (e) => {
    const { name, value } = e.target;
    setLoginForm((f) => ({ ...f, [name]: value }));
    setError('');
  };

  const handleRegChange = (e) => {
    const { name, value } = e.target;
    setRegForm((f) => ({ ...f, [name]: value }));
    setError('');
  };

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    const { status, payload } = await login(loginForm.email, loginForm.password);
    setLoading(false);
    if (status === 200 && payload?.access_token) {
      saveToken(payload.access_token);
      setResponse('Login successful. Token stored.');
    } else {
      const msg = payload?.detail || 'Invalid credentials. Please try again.';
      setError(Array.isArray(msg) ? msg.map((m) => m.msg).join(', ') : msg);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    const { status, payload } = await register(regForm.email, regForm.password, regForm.role);
    setLoading(false);
    if ((status === 200 || status === 201) && payload?.access_token) {
      saveToken(payload.access_token);
      setResponse('Registration successful. Token stored.');
    } else {
      const msg = payload?.detail || 'Registration failed. Please try again.';
      setError(Array.isArray(msg) ? msg.map((m) => m.msg).join(', ') : msg);
    }
  };

  return (
    <div className="auth-landing">
      {/* Left brand panel */}
      <div className="auth-brand">
        <div className="auth-brand-content">
          <div className="auth-logo">
            <span className="auth-logo-icon">🏢</span>
            <span className="auth-logo-text">PropManage</span>
          </div>
          <h1 className="auth-brand-title">
            Smart Property<br />Management<br />
            <span className="auth-brand-accent">Made Simple.</span>
          </h1>
          <p className="auth-brand-sub">
            One platform for tenants, vendors, and admins to collaborate on maintenance — powered by AI.
          </p>

          <div className="auth-features">
            <div className="auth-feature-item">
              <span className="auth-feature-icon">⚡</span>
              <div>
                <strong>AI-Powered Dispatch</strong>
                <p>Tickets are automatically routed to the best available vendor.</p>
              </div>
            </div>
            <div className="auth-feature-item">
              <span className="auth-feature-icon">🔍</span>
              <div>
                <strong>Semantic Search</strong>
                <p>Find any ticket instantly with natural language queries.</p>
              </div>
            </div>
            <div className="auth-feature-item">
              <span className="auth-feature-icon">📊</span>
              <div>
                <strong>Real-time Updates</strong>
                <p>Track ticket status from open to resolved in one view.</p>
              </div>
            </div>
          </div>
        </div>

        {/* Decorative blobs */}
        <div className="auth-blob auth-blob-1" />
        <div className="auth-blob auth-blob-2" />
        <div className="auth-blob auth-blob-3" />
      </div>

      {/* Right form panel */}
      <div className="auth-form-panel">
        <div className="auth-form-card">
          {/* Tab switcher */}
          <div className="auth-tabs">
            <button
              id="auth-tab-login"
              type="button"
              className={`auth-tab ${tab === 'login' ? 'auth-tab-active' : ''}`}
              onClick={() => { setTab('login'); setError(''); }}
            >
              Sign In
            </button>
            <button
              id="auth-tab-register"
              type="button"
              className={`auth-tab ${tab === 'register' ? 'auth-tab-active' : ''}`}
              onClick={() => { setTab('register'); setError(''); }}
            >
              Create Account
            </button>
            <div className={`auth-tab-indicator ${tab === 'register' ? 'auth-tab-indicator-right' : ''}`} />
          </div>

          {/* Login form */}
          {tab === 'login' && (
            <form id="login-form" className="auth-inner-form" onSubmit={handleLogin}>
              <div className="auth-form-header">
                <h2>Welcome back</h2>
                <p>Sign in to your account to continue</p>
              </div>

              <div className="auth-field">
                <label htmlFor="login-email">Email address</label>
                <div className="auth-input-wrap">
                  <span className="auth-input-icon">✉</span>
                  <input
                    id="login-email"
                    name="email"
                    type="email"
                    autoComplete="email"
                    value={loginForm.email}
                    onChange={handleLoginChange}
                    placeholder="you@example.com"
                    required
                  />
                </div>
              </div>

              <div className="auth-field">
                <label htmlFor="login-password">Password</label>
                <div className="auth-input-wrap">
                  <span className="auth-input-icon">🔒</span>
                  <input
                    id="login-password"
                    name="password"
                    type="password"
                    autoComplete="current-password"
                    value={loginForm.password}
                    onChange={handleLoginChange}
                    placeholder="Your password"
                    required
                  />
                </div>
              </div>

              {error && <div className="auth-error" role="alert">⚠ {error}</div>}

              <button id="login-submit" type="submit" className="auth-submit-btn" disabled={loading}>
                {loading ? <><span className="auth-btn-spinner" /> Signing in…</> : 'Sign In →'}
              </button>

              <p className="auth-switch-hint">
                Don't have an account?{' '}
                <button type="button" className="auth-link-btn" onClick={() => { setTab('register'); setError(''); }}>
                  Create one
                </button>
              </p>
            </form>
          )}

          {/* Register form */}
          {tab === 'register' && (
            <form id="register-form" className="auth-inner-form" onSubmit={handleRegister}>
              <div className="auth-form-header">
                <h2>Get started</h2>
                <p>Create your account in seconds</p>
              </div>

              <div className="auth-field">
                <label htmlFor="reg-email">Email address</label>
                <div className="auth-input-wrap">
                  <span className="auth-input-icon">✉</span>
                  <input
                    id="reg-email"
                    name="email"
                    type="email"
                    autoComplete="email"
                    value={regForm.email}
                    onChange={handleRegChange}
                    placeholder="you@example.com"
                    required
                  />
                </div>
              </div>

              <div className="auth-field">
                <label htmlFor="reg-password">Password</label>
                <div className="auth-input-wrap">
                  <span className="auth-input-icon">🔒</span>
                  <input
                    id="reg-password"
                    name="password"
                    type="password"
                    autoComplete="new-password"
                    value={regForm.password}
                    onChange={handleRegChange}
                    placeholder="Min. 8 characters"
                    required
                    minLength={8}
                  />
                </div>
              </div>

              {/* Role selector */}
              <div className="auth-field">
                <label>I am a…</label>
                <div className="auth-role-cards">
                  {ROLES.map(({ value, label, icon, desc }) => (
                    <button
                      key={value}
                      type="button"
                      id={`role-${value}`}
                      className={`auth-role-card ${regForm.role === value ? 'auth-role-selected' : ''}`}
                      onClick={() => setRegForm((f) => ({ ...f, role: value }))}
                      aria-pressed={regForm.role === value}
                    >
                      <span className="auth-role-icon">{icon}</span>
                      <span className="auth-role-label">{label}</span>
                      <span className="auth-role-desc">{desc}</span>
                    </button>
                  ))}
                </div>
              </div>

              {error && <div className="auth-error" role="alert">⚠ {error}</div>}

              <button id="register-submit" type="submit" className="auth-submit-btn" disabled={loading}>
                {loading ? <><span className="auth-btn-spinner" /> Creating account…</> : 'Create Account →'}
              </button>

              <p className="auth-switch-hint">
                Already have an account?{' '}
                <button type="button" className="auth-link-btn" onClick={() => { setTab('login'); setError(''); }}>
                  Sign in
                </button>
              </p>
            </form>
          )}
        </div>
      </div>
    </div>
  );
}

export default AuthPage;
