import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("sp_access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      const refresh = localStorage.getItem("sp_refresh_token");
      if (refresh) {
        try {
          const res = await axios.post(`${API_BASE_URL}/auth/token/refresh/`, { refresh });
          const newAccess = res.data.access;
          localStorage.setItem("sp_access_token", newAccess);
          if (res.data.refresh) {
            localStorage.setItem("sp_refresh_token", res.data.refresh);
          }
          original.headers.Authorization = `Bearer ${newAccess}`;
          return apiClient(original);
        } catch {
          localStorage.removeItem("sp_access_token");
          localStorage.removeItem("sp_refresh_token");
        }
      }
    }
    return Promise.reject(error);
  }
);
