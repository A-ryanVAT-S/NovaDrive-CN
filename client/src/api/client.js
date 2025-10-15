// API client for NovaDrive coordinator

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token') || 'dev_token';
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth
export const login = async (idToken) => {
  const response = await api.post('/api/auth/login', { id_token: idToken });
  return response.data;
};

// Upload
export const initUpload = async (filename, numChunks) => {
  const response = await api.post('/api/upload/init', {
    filename,
    num_chunks: numChunks,
  });
  return response.data;
};

export const completeUpload = async (fileId) => {
  const response = await api.post('/api/upload/complete', { file_id: fileId });
  return response.data;
};

// Download
export const getDownloadInfo = async (fileId) => {
  const response = await api.get(`/api/download/info/${fileId}`);
  return response.data;
};

// Files
export const listFiles = async () => {
  const response = await api.get('/api/files');
  return response.data;
};

export const deleteFile = async (fileId) => {
  const response = await api.delete(`/api/files/${fileId}`);
  return response.data;
};

// System
export const getSystemStats = async () => {
  const response = await api.get('/api/system/stats');
  return response.data;
};

export const healthCheck = async () => {
  const response = await api.get('/health');
  return response.data;
};

export default api;
