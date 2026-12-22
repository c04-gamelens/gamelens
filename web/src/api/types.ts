// Provvisori, fino a openapi.json
export type User = { name: string };

export type Stats = { games: number; shots: number; badges: number };
export type StatsScope = 'global' | 'me';
export type Api = {
  getPosts: () => Promise<Post[]>;
  getStats: (scope: StatsScope) => Promise<Stats | null>;
};
export type Post = {
  id: number;
  title: string;
  game: string;
  author: string;
  imageUrl?: string;
  likes: number;
  comments: number;
};
