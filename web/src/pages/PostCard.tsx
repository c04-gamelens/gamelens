import type { CSSProperties } from 'react';
import { USE_MOCK, type Post } from '../api';
import { giocoDemo } from '../demo';
import { Link } from 'react-router';

export function PostCard({ post }: { post: Post }) {
  const title = post.descrizione ?? `Post ${post.post_id}`;
  const demo = USE_MOCK ? giocoDemo(post.post_id) : null;
  return (
    <Link to={`/post/${post.post_id}`} className="card-link">
      <article
        className="card"
        style={{ '--hue': (post.post_id * 47) % 360 } as CSSProperties}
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
    </Link>
  );
}
