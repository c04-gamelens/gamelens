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
  getGames: () => Promise<Gioco[]>;
  publishPost: (scatto: NuovoScatto) => Promise<{ post_id: number }>;
};

export type ProfiloPubblico = Pick<
  User,
  'account_id' | 'nickname' | 'biografia' | 'avatar'
>;
export type Profilo = { utente: ProfiloPubblico; posts: Post[] };

export type Gioco = Pick<S['VideogiocoOutput'], 'igdb_id' | 'nome'>;
export type NuovoScatto = {
  immagine: File;
  videogioco_id: number;
  titolo: string; // il backend non ha ancora questo campo
  descrizione: string;
};
