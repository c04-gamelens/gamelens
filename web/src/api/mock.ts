import type { Api, Post, Stats, User } from './types';

export const fakeUser: User = { name: 'Utente demo' };

const posts: Post[] = Array.from({ length: 8 }, (_, i) => ({
  id: i + 1,
  title: `Post di prova ${i + 1}`,
  game: 'Gioco di esempio',
  author: `utente${i + 1}`,
  likes: 12 * (i + 1),
  comments: i,
}));
const stats: Stats = { users: 1250, posts: 8400, games: 320 };

async function respond<T>(data: T, empty: T): Promise<T> {
  const state = new URLSearchParams(location.search).get('stato');
  await new Promise((r) => setTimeout(r, state === 'lento' ? 60_000 : 400));
  if (state === 'errore') throw new Error('Errore simulato');
  return state === 'vuoto' ? empty : data;
}

export const mockApi: Api = {
  getPosts: () => respond(posts, []),
  getStats: () => respond<Stats | null>(stats, null),
};
