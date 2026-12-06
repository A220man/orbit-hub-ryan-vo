import type { HealthResponse, ModelResponse, ModelListResponse, ModelCreate, ModelUpdate } from '../types/api';

const API_BASE = '/api/v1';

function getAuthHeaders(options?: RequestInit): Record<string, string> {
  const token = typeof window !== 'undefined' ? localStorage.getItem('orbithub_token') : '';
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }
  if (options?.headers) {
    for (const [key, value] of Object.entries(options.headers)) {
      if (typeof value === 'string') {
        headers[key] = value;
      }
    }
  }
  return headers;
}

async function fetchJson<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    headers: getAuthHeaders(options),
    ...options,
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.status} ${response.statusText}`);
  }

  return response.json();
}

export const api = {
  health: {
    get: () => fetchJson<HealthResponse>('/health'),
  },
  models: {
    list: (params?: { page?: number; page_size?: number; name?: string; framework?: string; sort_by?: string; sort_order?: string }) => {
      const searchParams = new URLSearchParams();
      if (params?.page) searchParams.set('page', params.page.toString());
      if (params?.page_size) searchParams.set('page_size', params.page_size.toString());
      if (params?.name) searchParams.set('name', params.name);
      if (params?.framework) searchParams.set('framework', params.framework);
      if (params?.sort_by) searchParams.set('sort_by', params.sort_by);
      if (params?.sort_order) searchParams.set('sort_order', params.sort_order);
      const query = searchParams.toString();
      return fetchJson<ModelListResponse>(`/models${query ? `?${query}` : ''}`);
    },
    get: (id: string) => fetchJson<ModelResponse>(`/models/${id}`),
    create: (data: ModelCreate) =>
      fetchJson<ModelResponse>('/models', {
        method: 'POST',
        body: JSON.stringify(data),
      }),
    update: (id: string, data: ModelUpdate) =>
      fetchJson<ModelResponse>(`/models/${id}`, {
        method: 'PATCH',
        body: JSON.stringify(data),
      }),
    delete: (id: string) =>
      fetch(`/api/v1/models/${id}`, { method: 'DELETE', headers: getAuthHeaders() }).then((res) => {
        if (!res.ok) throw new Error(`API error: ${res.status} ${res.statusText}`);
      }),
  },
};
