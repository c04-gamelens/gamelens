import type { CSSProperties } from 'react';
import { Link } from 'react-router';
import { USE_MOCK, type Post } from '../api';
import { giocoDemo } from '../demo';

type Props = { post: Post; to?: string };

export function PostCard({ post, to }: Props) {
  const title = post.descrizione ?? `Post ${post.post_id}`;
  const demo = USE_MOCK ? giocoDemo(post.post_id) : null;
  const props = {
    className: 'card',
    style: { '--hue': (post.post_id * 47) % 360 } as CSSProperties,
    'aria-label': demo ? `${title}, ${demo.nome}` : title,
  };
  const content = (
    <>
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
    </>
  );

  return to ? (
    <Link {...props} to={to}>
      {content}
    </Link>
  ) : (
    <article {...props} tabIndex={0}>
      {content}
    </article>
  );
}
