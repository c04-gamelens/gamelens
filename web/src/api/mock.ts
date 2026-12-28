import { giocoDemo } from '../demo';
import { ApiError } from './http';
import type { Api, Post, PostDetail, Stats, StatsScope, User } from './types';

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

const posts: Post[] = Array.from({ length: 12 }, (_, i) => ({
  post_id: i + 1,
  utente_id: 1,
  videogioco_id: 1,
  cattura_id: i + 1,
  descrizione: `Post di prova ${i + 1}`,
  data_pubblicazione: '2026-12-01T10:00:00Z',
}));

// Stessi titolo, gioco e immagine della card, così il dettaglio corrisponde
const details: PostDetail[] = posts.map((p) => {
  const demo = giocoDemo(p.post_id);
  const senzaExtra = p.post_id % 3 === 0;
  return {
    post_id: p.post_id,
    titolo: p.descrizione ?? `Post ${p.post_id}`,
    descrizione: senzaExtra ? null : 'Descrizione di esempio dello scatto.',
    data_pubblicazione: p.data_pubblicazione,
    cloudinary_url: demo?.src ?? null,
    autore: { account_id: p.utente_id, nickname: 'Utente_105' },
    videogioco: {
      videogioco_id: p.videogioco_id,
      nome: demo?.nome ?? 'Gioco di esempio',
    },
  };
});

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
  getPost: async (id) => {
    await respond(null, null); // stessi ritardi ed errori simulati degli altri dati
    const post = details.find((p) => p.post_id === id);
    if (!post) throw new ApiError(404);
    return post;
  },
  getMe: () => respond<User | null>(loggedIn ? fakeUser : null, null),
  logout: async () => {
    loggedIn = false;
  },
  getPosts: () => respond(posts, []),
  getStats: (scope) => respond<Stats | null>(stats[scope], null),
};
