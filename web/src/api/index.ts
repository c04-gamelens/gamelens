import { useQuery } from '@tanstack/react-query';
import { mockApi } from './mock';
import { realApi } from './real';
import type { Api, StatsScope } from './types';

export type * from './types';
export const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false';
export const api: Api = USE_MOCK ? mockApi : realApi;

// Controlla solo lo status: vale sia per gli errori del mock sia per quelli reali
export const isNotFound = (e: unknown) =>
  (e as { status?: number } | null)?.status === 404;

export const usePosts = () =>
  useQuery({ queryKey: ['posts'], queryFn: api.getPosts });
export const useStats = (scope: StatsScope) =>
  useQuery({ queryKey: ['stats', scope], queryFn: () => api.getStats(scope) });

export const useProfile = (id: number) => {
  const me = useQuery({ queryKey: ['me'], queryFn: api.getMe });
  return useQuery({
    queryKey: ['profile', id, me.data?.account_id ?? null],
    queryFn: () => api.getProfile(id),
  });
};

export const useGames = () =>
  useQuery({ queryKey: ['games'], queryFn: api.getGames });
export const usePost = (id: number) =>
  useQuery({
    queryKey: ['post', id],
    queryFn: () => api.getPost(id),
    enabled: Number.isInteger(id),
    retry: (tentativi, e) => !isNotFound(e) && tentativi < 2,
  });
