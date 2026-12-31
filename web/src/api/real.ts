import { mockApi } from './mock';
import type { components } from './schema';
import type { Api, PostPage, User, PostDetail } from './types';

class ApiError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

async function http<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    ...options,
    credentials: 'include',
  });

  if (!response.ok) {
    throw new ApiError(
      response.statusText || 'Request failed',
      response.status
    );
  }
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

export const realApi: Api = {
  getPost: (id) => http<PostDetail>(`/api/posts/${id}`), // percorso da confermare col backend
  getMe: async () => {
    try {
      return await http<User>('/api/auth/me');
    } catch (e) {
      if (e instanceof ApiError && e.status === 401) return null;
      throw e;
    }
  },
  logout: async () => {
    await http<void>('/api/auth/logout', { method: 'POST' });
  },
  getPosts: async () =>
    (await http<PostPage>('/api/posts?page=1&size=24')).items,
  getProfile: (id) => mockApi.getProfile(id),
  deletePost: (id) => mockApi.deletePost(id),
  getGames: () => mockApi.getGames(),
  publishPost: (scatto) => mockApi.publishPost(scatto),
  getStats: async (scope) => {
    if (scope === 'me') return mockApi.getStats('me'); // non esiste ancora nel backend
    const s =
      await http<components['schemas']['StatistichePiattaformaOutput']>(
        '/api/stats'
      );
    return {
      games: s.totale_giochi ?? 0,
      shots: s.totale_post ?? 0,
      badges: null,
    };
  },
};
