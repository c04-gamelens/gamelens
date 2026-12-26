import type { CSSProperties } from 'react';
import { USE_MOCK, type Post } from '../api';
import { giocoDemo } from '../demo';

export function PostCard({ post }: { post: Post }) {
  const title = post.descrizione ?? `Post ${post.post_id}`;
  const demo = USE_MOCK ? giocoDemo(post.post_id) : null;
  return (
    <article
      className="card"
      style={{ '--hue': (post.post_id * 47) % 360 } as CSSProperties}
      tabIndex={0}
      aria-label={demo ? `${title}, ${demo.nome}` : title}
    >
      {demo && (
        <img
          src={demo.src}
          alt=""
          loading="lazy"
          onError={(e) => (e.currentTarget.hidden = true)}
        />
      )}
      <div className="card__title">
        <strong>{title}</strong>
        {demo && <span>{demo.nome}</span>}
      </div>
    </article>
  );
}
