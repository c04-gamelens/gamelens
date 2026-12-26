import type { components } from './schema';

type S = components['schemas'];
export type User = S['UtenteOutput'];
export type Post = S['PostOutput'];
export type PostPage = S['Pagina_PostOutput_'];
export type Stats = { games: number; shots: number; badges: number | null };
export type StatsScope = 'global' | 'me';
export type Api = {
  getMe: () => Promise<User | null>;
  logout: () => Promise<void>;
  getPosts: () => Promise<Post[]>;
  getStats: (scope: StatsScope) => Promise<Stats | null>;
};
