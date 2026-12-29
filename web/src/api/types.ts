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
  getProfile: (id: number) => Promise<Profilo | null>;
  deletePost: (id: number) => Promise<void>;
  getStats: (scope: StatsScope) => Promise<Stats | null>;
};

export type ProfiloPubblico = Pick<
  User,
  'account_id' | 'nickname' | 'biografia' | 'avatar'
>;
export type Profilo = { utente: ProfiloPubblico; posts: Post[] };
