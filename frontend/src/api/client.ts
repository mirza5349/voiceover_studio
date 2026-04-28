import {
  Audio,
  GenerateRequest,
  StorageInfo,
  VoicesResponse,
} from '../types';

const API = '/api';

interface FetchOptions {
  method?: string;
  headers?: Record<string, string>;
  body?: unknown;
}

async function jsonFetch<T>(url: string, init?: FetchOptions): Promise<T> {
  const headers: Record<string, string> = {
    Accept: 'application/json',
    ...(init?.headers ?? {}),
  };
  let body: BodyInit | undefined;
  if (init?.body !== undefined && init.body !== null) {
    if (typeof init.body === 'string' || init.body instanceof FormData) {
      body = init.body as BodyInit;
    } else {
      headers['Content-Type'] = 'application/json';
      body = JSON.stringify(init.body);
    }
  }
  const res = await fetch(url, {
    method: init?.method ?? (body ? 'POST' : 'GET'),
    headers,
    body,
  });
  if (!res.ok) {
    let message = `${res.status} ${res.statusText}`;
    try {
      const data = await res.json();
      if (data?.detail) message = String(data.detail);
    } catch (_) {
      // ignore
    }
    throw new Error(message);
  }
  if (res.status === 204) return undefined as T;
  return (await res.json()) as T;
}

export const api = {
  listVoices: () => jsonFetch<VoicesResponse>(`${API}/voices`),
  previewVoiceUrl: (voiceId: string) => `${API}/voices/${encodeURIComponent(voiceId)}/preview`,

  listAudios: (sort: string = 'newest') =>
    jsonFetch<Audio[]>(`${API}/audios?sort=${encodeURIComponent(sort)}`),
  getStorage: () => jsonFetch<StorageInfo>(`${API}/audios/storage`),
  patchAudio: (id: string, title: string) =>
    jsonFetch<Audio>(`${API}/audios/${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body: { title },
    }),
  deleteAudio: (id: string) =>
    jsonFetch<void>(`${API}/audios/${encodeURIComponent(id)}`, { method: 'DELETE' }),
  downloadAudioUrl: (id: string) =>
    `${API}/audios/${encodeURIComponent(id)}/download`,
  exportAll: async (ids?: string[]): Promise<Blob> => {
    const res = await fetch(`${API}/audios/export-all`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ids: ids && ids.length > 0 ? ids : null }),
    });
    if (!res.ok) {
      let detail = `${res.status} ${res.statusText}`;
      try {
        const data = await res.json();
        if (data?.detail) detail = String(data.detail);
      } catch (_) {
        // ignore
      }
      throw new Error(detail);
    }
    return await res.blob();
  },

  generate: (req: GenerateRequest) =>
    jsonFetch<{ audios: Audio[] }>(`${API}/tts/generate`, {
      method: 'POST',
      body: req,
    }),
};
