import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/';
    }
    return Promise.reject(error);
  }
);

// Authentication
export const authAPI = {
  login: async (username, password) => {
    const response = await api.post('/auth/login', { username, password });
    return response.data;
  },
  
  verify: async () => {
    const response = await api.get('/auth/verify');
    return response.data;
  },
  
  logout: async () => {
    const response = await api.post('/auth/logout');
    return response.data;
  },
};

// Clients
export const clientsAPI = {
  getAll: async () => {
    const response = await api.get('/clients');
    return response.data;
  },
  
  getById: async (id) => {
    const response = await api.get(`/clients/${id}`);
    return response.data;
  },
  
  getStats: async (id) => {
    const response = await api.get(`/clients/${id}/stats`);
    return response.data;
  },
};

// Alerts
export const alertsAPI = {
  getAll: async (params = {}) => {
    const response = await api.get('/alerts', { params });
    return response.data;
  },
  
  getById: async (id) => {
    const response = await api.get(`/alerts/${id}`);
    return response.data;
  },
  
  generateReport: async (id) => {
    const response = await api.post(`/alerts/${id}/report`);
    return response.data;
  },
};

// Analytics
export const analyticsAPI = {
  getTrends: async (timeRange = '24h') => {
    const response = await api.get('/analytics/trends', { params: { time_range: timeRange } });
    return response.data;
  },
  
  getSeverityDistribution: async () => {
    const response = await api.get('/analytics/severity');
    return response.data;
  },
  
  getTopUsers: async () => {
    const response = await api.get('/analytics/top-users');
    return response.data;
  },
  
  getSummary: async () => {
    const response = await api.get('/analytics/summary');
    return response.data;
  },
};

// Traffic Simulation
export const trafficAPI = {
  simulate: async (config) => {
    const response = await api.post('/traffic/simulate', config);
    return response.data;
  },
  
  getLogs: async (limit = 100) => {
    const response = await api.get('/traffic/logs', { params: { limit } });
    return response.data;
  },
  
  getStats: async () => {
    const response = await api.get('/traffic/stats');
    return response.data;
  },
};

// Playbooks
export const playbooksAPI = {
  getAll: async () => {
    const response = await api.get('/playbooks');
    return response.data;
  },
  
  getById: async (id) => {
    const response = await api.get(`/playbooks/${id}`);
    return response.data;
  },
  
  run: async (playbookId, alertId) => {
    const response = await api.post('/playbooks/run', { 
      playbook_id: playbookId, 
      alert_id: alertId 
    });
    return response.data;
  },
  
  getLogs: async () => {
    const response = await api.get('/playbooks/logs');
    return response.data;
  },
  
  getStats: async () => {
    const response = await api.get('/playbooks/stats');
    return response.data;
  },
};

// Reports
export const reportsAPI = {
  generate: async (config) => {
    const response = await api.post('/reports/generate', config);
    return response.data;
  },
  
  getAll: async () => {
    const response = await api.get('/reports');
    return response.data;
  },
  
  getById: async (id) => {
    const response = await api.get(`/reports/${id}`);
    return response.data;
  },
  
  download: async (id) => {
    const response = await api.get(`/reports/download/${id}`, {
      responseType: 'blob',
    });
    return response.data;
  },
  
  delete: async (id) => {
    const response = await api.delete(`/reports/${id}`);
    return response.data;
  },
};

// Notifications
export const notificationsAPI = {
  getAll: async () => {
    const response = await api.get('/notifications');
    return response.data;
  },
  
  markAsRead: async (id) => {
    const response = await api.post(`/notifications/${id}/read`);
    return response.data;
  },
  
  markAllAsRead: async () => {
    const response = await api.post('/notifications/mark-all-read');
    return response.data;
  },
  
  delete: async (id) => {
    const response = await api.delete(`/notifications/${id}`);
    return response.data;
  },
};

// Learning API
export const learningAPI = {
  trainModel: async (clientId) => {
    const response = await api.post(`/learning/train/${clientId}`);
    return response.data;
  },

  analyzeEvents: async (clientId, events) => {
    const response = await api.post(`/learning/analyze/${clientId}`, events);
    return response.data;
  },

  getInsights: async (clientId) => {
    const response = await api.get(`/learning/insights/${clientId}`);
    return response.data;
  },

  getBenchmark: async (clientId) => {
    const response = await api.get(`/learning/benchmark/${clientId}`);
    return response.data;
  },
};

// Dashboard
export const dashboardAPI = {
  getOverview: async () => {
    const response = await api.get('/dashboard/overview');
    return response.data;
  },
  
  getRecentAlerts: async (limit = 5) => {
    const response = await api.get('/alerts', { params: { limit } });
    return response.data;
  },
  
  getSystemHealth: async () => {
    const response = await api.get('/system/health');
    return response.data;
  },
  
  getSummary: async (clientId = null) => {
    const params = clientId ? { client_id: clientId } : {};
    const response = await api.get('/dashboard/summary', { params });
    return response.data;
  },
  
  getAIInsights: async (clientId = null) => {
    const params = clientId ? { client_id: clientId } : {};
    const response = await api.get('/dashboard/ai-insights', { params });
    return response.data;
  },
};

// User Preferences
export const preferencesAPI = {
  get: async () => {
    const response = await api.get('/api/preferences');
    return response.data;
  },
  
  save: async (preferences) => {
    const response = await api.post('/api/preferences', preferences);
    return response.data;
  },
};

// AI Progress
export const aiProgressAPI = {
  get: async () => {
    const response = await api.get('/api/ai-progress');
    return response.data;
  },
};

// WebSocket connections
export const createWebSocketConnection = (endpoint) => {
  const wsUrl = `ws://localhost:8000${endpoint}`;
  return new WebSocket(wsUrl);
};

export default api;