import { trovaProfilo } from './mockProfilo';
import type { Api, Post, Stats, StatsScope, User } from './types';

export const fakeUser: User = {
  account_id: 1,
  nickname: 'FrameofMind',
  email: 'demo@gamelens.test',
  stato_account: 'ATTIVO',
};

let loggedIn = false;
export const setMockLogin = (value: boolean) => {
  loggedIn = value;
};

let posts: Post[] = Array.from({ length: 12 }, (_, i) => ({
  post_id: i + 1,
  utente_id: 1,
  videogioco_id: 1,
  cattura_id: i + 1,
  descrizione: `Post di prova ${i + 1}`,
  data_pubblicazione: '2026-12-01T10:00:00Z',
}));

const postHome: Post[] = Array.from({ length: 12 }, (_, i) => ({
  post_id: 201 + i,
  utente_id: 2,
  videogioco_id: 1,
  cattura_id: 201 + i,
  descrizione: `Scatto della community ${i + 1}`,
  data_pubblicazione: '2026-12-03T10:00:00Z',
}));
const stats: Record<StatsScope, Stats> = {
  global: { games: 126, shots: 769, badges: 420 },
  me: { games: 32, shots: 123, badges: 43 },
};

async function respond<T>(data: T, empty: T): Promise<T> {
  const state = new URLSearchParams(location.search).get('stato');
  await new Promise((r) => setTimeout(r, state === 'lento' ? 60_000 : 400));
  if (state === 'errore') throw new Error('Errore simulato');
  return state === 'vuoto' ? empty : data;
}

export const mockApi: Api = {
  getMe: () => respond<User | null>(loggedIn ? fakeUser : null, null),
  logout: async () => {
    loggedIn = false;
  },
  getPosts: () => respond(postHome, []),
  getProfile: (id) => {
    const profilo = trovaProfilo(id, loggedIn ? fakeUser : null, posts);
    return respond(profilo, profilo && { ...profilo, posts: [] });
  },
  deletePost: async (id) => {
    await respond(null, null);
    posts = posts.filter((p) => p.post_id !== id);
  },
  getStats: (scope) => respond<Stats | null>(stats[scope], null),
};
