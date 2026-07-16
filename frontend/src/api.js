const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

const request = async (path, method = 'GET', body, token) => {
  const headers = { 'Content-Type': 'application/json' };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  const text = await response.text();
  const payload = text ? JSON.parse(text) : null;
  return { status: response.status, payload };
};

export const login = (email, password) => request('/api/auth/login', 'POST', { email, password });
export const register = (email, password, role) => request('/api/auth/register', 'POST', { email, password, role });
export const createTenant = (name, email, token) => request('/api/tenants', 'POST', { name, email }, token);
export const getTenants = (token) => request('/api/tenants', 'GET', null, token);
export const createTicket = (ticket, token) => request('/api/tickets/', 'POST', ticket, token);
export const listTickets = (token, limit = 50, cursor = null) => {
  const params = new URLSearchParams({ limit });
  if (cursor) params.append('cursor', cursor);
  return request(`/api/tickets/?${params.toString()}`, 'GET', null, token);
};
export const searchTickets = (params, token) => request(`/api/search?${params.toString()}`, 'GET', null, token);
export const getMyVendorProfile = (token) => request('/api/vendors/me', 'GET', null, token);
export const updateMyVendorProfile = (data, token) => request('/api/vendors/me', 'PUT', data, token);
export const getAllTickets = (token) => request('/api/tickets/all', 'GET', null, token);

