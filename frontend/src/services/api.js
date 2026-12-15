import axios from 'axios';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

// Attach JWT Bearer token automatically on every request
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('scamshield_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Extract friendly error messages and clear expired sessions on 401
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const path = window.location.pathname;
      if (!['/login', '/register', '/forgot-password', '/'].includes(path)) {
        localStorage.removeItem('scamshield_token');
        localStorage.removeItem('scamshield_user');
        window.dispatchEvent(new Event('scamshield:unauthorized'));
      }
    }
    return Promise.reject(error);
  }
);

export const getApiErrorMessage = (error, fallback = 'Something went wrong. Please try again.') => {
  if (error?.response?.data?.detail) {
    const detail = error.response.data.detail;
    return typeof detail === 'string' ? detail : fallback;
  }
  if (error?.message === 'Network Error') {
    return 'Unable to reach ScamShield AI backend server. Ensure FastAPI is running on port 8000.';
  }
  return error?.message || fallback;
};

export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
  updateProfile: (data) => api.put('/auth/profile', data),
  forgotPassword: (email) => api.post('/auth/forgot-password', { email }),
  resetPassword: (data) => api.post('/auth/reset-password', data),
};

export const scanAPI = {
  scanMessage: (message) => api.post('/scan/message', { message }),
  scanEmail: (data) => api.post('/scan/email', data),
  scanUrl: (url) => api.post('/scan/url', { url }),
  getExamples: () => api.get('/scan/examples'),
  getModelMetrics: () => api.get('/scan/model-metrics'),
};

export const historyAPI = {
  list: (params) => api.get('/history', { params }),
  getById: (scanId) => api.get(`/history/${scanId}`),
  delete: (scanId) => api.delete(`/history/${scanId}`),
  submitFeedback: (scanId, data) => api.post(`/history/${scanId}/feedback`, data),
};

export const reportsAPI = {
  create: (data) => api.post('/reports', data),
  listMine: () => api.get('/reports'),
};

export const dashboardAPI = {
  getStats: () => api.get('/dashboard/stats'),
  getAnalytics: () => api.get('/dashboard/analytics'),
};

export const adminAPI = {
  getOverview: () => api.get('/admin/overview'),
  listUsers: (search = '') => api.get('/admin/users', { params: search ? { search } : {} }),
  updateUserRole: (userId, role) => api.put(`/admin/users/${userId}/role`, { role }),
  deleteUser: (userId) => api.delete(`/admin/users/${userId}`),
  listReports: (status = 'All') =>
    api.get('/admin/reports', { params: status !== 'All' ? { status } : {} }),
  updateReport: (reportId, data) => api.put(`/admin/reports/${reportId}`, data),
  deleteReport: (reportId) => api.delete(`/admin/reports/${reportId}`),
};

export default api;
