import { useState, useEffect } from 'react';
import { getMyVendorProfile, updateMyVendorProfile } from '../api';

const SERVICE_CATEGORIES = [
  { value: 'Plumbing', icon: '🔧' },
  { value: 'Electrical', icon: '⚡' },
  { value: 'HVAC', icon: '❄️' },
  { value: 'Cleaning', icon: '🧹' },
  { value: 'Carpentry', icon: '🪚' },
  { value: 'Painting', icon: '🎨' },
  { value: 'Landscaping', icon: '🌿' },
  { value: 'General', icon: '🛠️' },
];

function StarRating({ value }) {
  if (!value) return null;
  const stars = Math.round(value);
  return (
    <div className="star-rating" aria-label={`Rating: ${value} out of 5`}>
      {[1, 2, 3, 4, 5].map((s) => (
        <span key={s} className={s <= stars ? 'star filled' : 'star'}>★</span>
      ))}
      <span className="rating-value">{value.toFixed(1)}</span>
    </div>
  );
}

function VendorProfilePage({ token, setResponse }) {
  const [form, setForm] = useState({
    name: '',
    category: 'General',
    service_area: '',
    availability_status: 'AVAILABLE',
  });
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState('');

  // Decode email from JWT for display
  const vendorEmail = (() => {
    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      return payload.email || '';
    } catch {
      return '';
    }
  })();

  useEffect(() => {
    if (!token) return;
    setLoading(true);
    getMyVendorProfile(token).then(({ status, payload }) => {
      if (status === 200 && payload) {
        setProfile(payload);
        setForm({
          name: payload.name || '',
          category: payload.category || 'General',
          service_area: payload.service_area || '',
          availability_status: payload.availability_status || 'AVAILABLE',
        });
      }
      setLoading(false);
    }).catch(() => setLoading(false));
  }, [token]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((f) => ({ ...f, [name]: value }));
    setSaved(false);
    setError('');
  };

  const handleCategorySelect = (cat) => {
    setForm((f) => ({ ...f, category: cat }));
    setSaved(false);
    setError('');
  };

  const handleAvailabilityToggle = () => {
    setForm((f) => ({
      ...f,
      availability_status: f.availability_status === 'AVAILABLE' ? 'BUSY' : 'AVAILABLE',
    }));
    setSaved(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.name.trim()) { setError('Business name is required.'); return; }
    setSaving(true);
    setError('');
    const { status, payload } = await updateMyVendorProfile(form, token);
    setSaving(false);
    if (status === 200) {
      setProfile(payload);
      setSaved(true);
      setResponse('Vendor profile saved successfully.');
      setTimeout(() => setSaved(false), 3000);
    } else {
      const msg = payload?.detail || 'Failed to save profile.';
      setError(Array.isArray(msg) ? msg.map((e) => e.msg).join(', ') : msg);
      setResponse(JSON.stringify(payload, null, 2));
    }
  };

  if (!token) {
    return (
      <section className="vendor-profile-page">
        <div className="vendor-empty-state">
          <span className="vendor-empty-icon">🔒</span>
          <p>Please log in as a Vendor to manage your profile.</p>
        </div>
      </section>
    );
  }

  return (
    <section className="vendor-profile-page">
      {/* Hero banner */}
      <div className="vendor-hero">
        <div className="vendor-hero-avatar">
          {form.name ? form.name.charAt(0).toUpperCase() : '🛠️'}
        </div>
        <div className="vendor-hero-info">
          <h2 className="vendor-hero-name">{form.name || 'Your Business Name'}</h2>
          <div className="vendor-hero-meta">
            {vendorEmail && <span className="vendor-email-badge">✉ {vendorEmail}</span>}
            <span className={`availability-badge ${form.availability_status === 'AVAILABLE' ? 'avail' : 'busy'}`}>
              {form.availability_status === 'AVAILABLE' ? '● Available' : '● Busy'}
            </span>
            {profile?.rating && <StarRating value={profile.rating} />}
          </div>
        </div>
      </div>

      {loading ? (
        <div className="vendor-loading">
          <div className="vendor-spinner" />
          <p>Loading your profile…</p>
        </div>
      ) : (
        <form id="vendor-profile-form" className="vendor-form-card" onSubmit={handleSubmit}>
          <h3 className="vendor-form-title">
            <span className="vendor-form-icon">🗂</span>
            Service Details
          </h3>

          {/* Business Name */}
          <div className="form-group">
            <label htmlFor="vendor-name">Business Name <span className="required-star">*</span></label>
            <input
              id="vendor-name"
              name="name"
              type="text"
              value={form.name}
              onChange={handleChange}
              placeholder="e.g. Swift Plumbers LLC"
              required
            />
          </div>

          {/* Category chips */}
          <div className="form-group">
            <label>Service Category <span className="required-star">*</span></label>
            <div className="category-chips" role="group" aria-label="Service category">
              {SERVICE_CATEGORIES.map(({ value, icon }) => (
                <button
                  key={value}
                  type="button"
                  id={`cat-${value}`}
                  className={`category-chip ${form.category === value ? 'selected' : ''}`}
                  onClick={() => handleCategorySelect(value)}
                  aria-pressed={form.category === value}
                >
                  <span className="chip-icon">{icon}</span>
                  {value}
                </button>
              ))}
            </div>
          </div>

          {/* Service Area */}
          <div className="form-group">
            <label htmlFor="vendor-service-area">Service Area</label>
            <input
              id="vendor-service-area"
              name="service_area"
              type="text"
              value={form.service_area}
              onChange={handleChange}
              placeholder="e.g. Downtown, North District, All Zones"
            />
          </div>

          {/* Availability toggle */}
          <div className="form-group availability-row">
            <label>Availability</label>
            <div className="availability-toggle-wrap">
              <button
                id="availability-toggle"
                type="button"
                className={`availability-toggle ${form.availability_status === 'AVAILABLE' ? 'on' : 'off'}`}
                onClick={handleAvailabilityToggle}
                aria-label={`Toggle availability, currently ${form.availability_status}`}
              >
                <span className="toggle-knob" />
              </button>
              <span className={`toggle-label ${form.availability_status === 'AVAILABLE' ? 'avail-text' : 'busy-text'}`}>
                {form.availability_status === 'AVAILABLE' ? 'Available for assignments' : 'Currently busy'}
              </span>
            </div>
          </div>

          {/* Error */}
          {error && <p className="vendor-error" role="alert">{error}</p>}

          {/* Submit */}
          <button
            id="vendor-profile-submit"
            type="submit"
            className={`vendor-save-btn ${saving ? 'saving' : ''} ${saved ? 'saved' : ''}`}
            disabled={saving}
          >
            {saving ? (
              <><span className="btn-spinner" /> Saving…</>
            ) : saved ? (
              <>✓ Profile Saved!</>
            ) : (
              <>Save Profile</>
            )}
          </button>
        </form>
      )}

      {/* Info callout */}
      <div className="vendor-info-callout">
        <span className="callout-icon">💡</span>
        <p>
          Keep your profile up to date — admins use your <strong>category</strong> and{' '}
          <strong>service area</strong> to match you with maintenance tickets automatically.
        </p>
      </div>
    </section>
  );
}

export default VendorProfilePage;
