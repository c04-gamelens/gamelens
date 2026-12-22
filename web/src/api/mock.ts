import type { Api, Post, Stats, StatsScope, User } from './types';

export const fakeUser: User = { name: 'FrameofMind' };

const posts: Post[] = Array.from({ length: 12 }, (_, i) => ({
  id: i + 1,
  title: `Post di prova ${i + 1}`,
  game: 'Gioco di esempio',
  author: `utente${i + 1}`,
  likes: 12 * (i + 1),
  comments: i,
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
  getPosts: () => respond(posts, []),
  getStats: (scope) => respond<Stats | null>(stats[scope], null),
};
