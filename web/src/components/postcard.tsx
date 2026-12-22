import type { Post } from '../api';

export function PostCard({ post }: { post: Post }) {
  return (
    <article className="card">
      {post.imageUrl ? (
        <img
          className="card__media"
          src={post.imageUrl}
          alt={post.title}
          loading="lazy"
        />
      ) : (
        <div className="card__media" />
      )}
      <div className="card__body">
        <h3>{post.title}</h3>
        <p>
          {post.game}, di {post.author}
        </p>
        <p>
          Mi piace: {post.likes}, commenti: {post.comments}
        </p>
      </div>
    </article>
  );
}
