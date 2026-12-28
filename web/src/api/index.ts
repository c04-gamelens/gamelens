import { useQuery } from '@tanstack/react-query';
import { mockApi } from './mock';
import { realApi } from './real';
import type { Api, StatsScope } from './types';

export type * from './types';
export const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false';
export const api: Api = USE_MOCK ? mockApi : realApi;

export const usePosts = () =>
  useQuery({ queryKey: ['posts'], queryFn: api.getPosts });
export const useStats = (scope: StatsScope) =>
  useQuery({ queryKey: ['stats', scope], queryFn: () => api.getStats(scope) });
export const usePost = (id: number) =>
  useQuery({
    queryKey: ['post', id],
    queryFn: () => api.getPost(id),
    enabled: Number.isInteger(id),
  });
