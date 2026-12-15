import axios from 'axios';
import type {
  AnalyticsOverview,
  DepreciationMethod,
  DepreciationSchedule,
  ForecastResult,
  TopsisResult,
} from '../types';

const api = axios.create({
  baseURL: '/api',
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  login: (username: string, password: string) =>
    api.post('/auth/login', { username, password }),
  me: () => api.get('/auth/me'),
  register: (data: any) => api.post('/auth/register', data),
};

export const assetsApi = {
  getAll: (params?: Record<string, string>) => api.get('/assets', { params }),
  getById: (id: string) => api.get(`/assets/${id}`),
  create: (data: any) => api.post('/assets', data),
  update: (id: string, data: any) => api.put(`/assets/${id}`, data),
  delete: (id: string) => api.delete(`/assets/${id}`),
};

export const departmentsApi = {
  getAll: () => api.get('/departments'),
  create: (data: any) => api.post('/departments', data),
  update: (id: string, data: any) => api.put(`/departments/${id}`, data),
  delete: (id: string) => api.delete(`/departments/${id}`),
};

export const categoriesApi = {
  getAll: () => api.get('/categories'),
  create: (data: any) => api.post('/categories', data),
  update: (id: string, data: any) => api.put(`/categories/${id}`, data),
  delete: (id: string) => api.delete(`/categories/${id}`),
};

export const employeesApi = {
  getAll: (params?: Record<string, string>) => api.get('/employees', { params }),
  create: (data: any) => api.post('/employees', data),
  update: (id: string, data: any) => api.put(`/employees/${id}`, data),
  delete: (id: string) => api.delete(`/employees/${id}`),
};

export const movementsApi = {
  getAll: (params?: Record<string, string>) => api.get('/movements', { params }),
  create: (data: any) => api.post('/movements', data),
};

export const disposalsApi = {
  getAll: () => api.get('/disposals'),
  create: (data: any) => api.post('/disposals', data),
};

export const statisticsApi = {
  get: () => api.get('/statistics'),
};

export const depreciationApi = {
  getMethods: () => api.get<DepreciationMethod[]>('/assets/depreciation/methods'),
  getOverview: () => api.get('/assets/depreciation/overview'),
  getByAsset: (id: string) => api.get(`/assets/depreciation/${id}`),
  getSchedule: (id: string, params?: Record<string, string | number>) =>
    api.get<DepreciationSchedule>(`/assets/depreciation/schedule/${id}`, { params }),
  compare: (id: string, params?: Record<string, string | number>) =>
    api.get<DepreciationSchedule[]>(`/assets/depreciation/compare/${id}`, { params }),
};

export const analyticsApi = {
  overview: () => api.get<AnalyticsOverview>('/analytics/overview'),
  ranking: (limit = 10) => api.get<TopsisResult>('/analytics/ranking', { params: { limit } }),
  forecast: (months = 12, method = 'linear') =>
    api.get<ForecastResult>('/analytics/forecast', { params: { months, method } }),
};

export default api;
