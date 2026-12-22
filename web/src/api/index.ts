import { useQuery } from '@tanstack/react-query';
import { mockApi } from './mock';
import type { Api, StatsScope } from './types';

export type * from './types';
export const api: Api = mockApi; // unico cambio quando c'è il backend

export const usePosts = () =>
  useQuery({ queryKey: ['posts'], queryFn: api.getPosts });
export const useStats = (scope: StatsScope) =>
  useQuery({ queryKey: ['stats', scope], queryFn: () => api.getStats(scope) });
