import { useQuery } from '@tanstack/react-query';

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
export type Stats = {
  shots: ReactNode;
  badges: ReactNode;
  users: number;
  posts: number;
  games: number;
};

const posts: Post[] = Array.from({ length: 8 }, (_, i) => ({
  id: i + 1,
  title: `Post di prova ${i + 1}`,
  game: 'Gioco di esempio',
  author: `utente${i + 1}`,
  likes: 12 * (i + 1),
  comments: i,
}));

const stats: Stats = { users: 1250, posts: 8400, games: 320 };

export const usePosts = () =>
  useQuery({
    queryKey: ['posts'],
    queryFn: async (): Promise<Post[]> => posts,
  });

export const useStats = (p0: string) =>
  useQuery({ queryKey: ['stats'], queryFn: async (): Promise<Stats> => stats });
