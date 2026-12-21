// Provvisori, fino a openapi.json
export type User = { name: string };
export type Post = {
  id: number;
  title: string;
  game: string;
  author: string;
  imageUrl?: string;
  likes: number;
  comments: number;
};
export type Stats = { users: number; posts: number; games: number };
export type Api = {
  getPosts: () => Promise<Post[]>;
  getStats: () => Promise<Stats | null>;
};
