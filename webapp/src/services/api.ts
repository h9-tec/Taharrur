import axios, { AxiosError } from 'axios';
import type {
  ThoughtProcessRequest,
  ThoughtResponse,
  UrgeHandleRequest,
  UrgeResponse,
  ProgressData,
  ApiResponse
} from '../types';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    console.error('API Error:', error.message);
    return Promise.reject(error);
  }
);

export const healthCheck = async (): Promise<ApiResponse<{ status: string; ollama_running: boolean }>> => {
  try {
    const response = await api.get('/health');
    return { data: response.data, status: response.status };
  } catch (error) {
    return { error: 'Connection failed', status: 500 };
  }
};

export const processThought = async (
  request: ThoughtProcessRequest
): Promise<ApiResponse<ThoughtResponse>> => {
  try {
    const response = await api.post<ThoughtResponse>('/api/thought/process', request);
    return { data: response.data, status: response.status };
  } catch (error) {
    const axiosError = error as AxiosError;
    return {
      error: axiosError.message || 'Failed to process thought',
      status: axiosError.response?.status || 500
    };
  }
};

export const handleUrge = async (
  request: UrgeHandleRequest
): Promise<ApiResponse<UrgeResponse>> => {
  try {
    const response = await api.post<UrgeResponse>('/api/urge/handle', request);
    return { data: response.data, status: response.status };
  } catch (error) {
    const axiosError = error as AxiosError;
    return {
      error: axiosError.message || 'Failed to handle urge',
      status: axiosError.response?.status || 500
    };
  }
};

export const getProgress = async (days: number = 7): Promise<ApiResponse<ProgressData>> => {
  try {
    const response = await api.get<ProgressData>(`/api/progress?days=${days}`);
    return { data: response.data, status: response.status };
  } catch (error) {
    const axiosError = error as AxiosError;
    return {
      error: axiosError.message || 'Failed to fetch progress',
      status: axiosError.response?.status || 500
    };
  }
};

export default api;
