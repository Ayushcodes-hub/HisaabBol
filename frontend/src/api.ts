
import axios, { AxiosError } from "axios";
import { supabase } from "./supabase";

const baseURL =
  import.meta.env.VITE_API_URL?.trim() ||
  "http://127.0.0.1:8000";

export const api = axios.create({
  baseURL,
  timeout: 30000,
  headers: {
    "Content-Type": "application/json"
  }
});

api.interceptors.request.use(
  async (config) => {
    const { data, error } = await supabase.auth.getSession();

    if (error) {
      throw error;
    }

    const token = data.session?.access_token;

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    } else {
      delete config.headers.Authorization;
    }

    return config;
  },
  (error) => Promise.reject(error)
);

api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    console.error("HisaabBol API error:", {
      url: error.config?.url,
      method: error.config?.method,
      status: error.response?.status,
      response: error.response?.data,
      message: error.message
    });

    return Promise.reject(error);
  }
);

export function getApiError(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const data = error.response?.data as
      | { detail?: string; message?: string }
      | undefined;

    if (data?.detail) return data.detail;
    if (data?.message) return data.message;

    if (error.code === "ECONNABORTED") {
      return "The server took too long to respond. Please try again.";
    }

    if (!error.response) {
      return "Cannot reach HisaabBol server. Check the backend and connection.";
    }

    return `Request failed with status ${error.response.status}.`;
  }

  return error instanceof Error
    ? error.message
    : "An unexpected error occurred.";
}
