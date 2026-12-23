import type { CSSProperties } from 'react';
import type { Post } from '../api';

export function PostCard({ post }: { post: Post }) {
  const title = post.descrizione ?? `Post ${post.post_id}`;
  return (
    <article
      className="card"
      style={{ '--hue': (post.post_id * 47) % 360 } as CSSProperties}
      title={title}
      aria-label={title}
    />
  );
}
