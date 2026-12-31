import type { Post } from './api';

// Il feed riparte dal post successivo a quello aperto
export function continuation(list: Post[], openId: number): Post[] {
  const i = list.findIndex((p) => p.post_id === openId);
  return i === -1 ? list : [...list.slice(i + 1), ...list.slice(0, i)];
}
