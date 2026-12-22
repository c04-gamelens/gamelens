import type { Post } from '../api/types';

export function PostCard({ post }: { post: Post }) {
  const hue =
    ([...String(post.id)].reduce((n, c) => n + c.charCodeAt(0), 0) * 47) % 360;
  return (
    <a
      className="gl-card"
      href={`/post/${post.id}`}
      style={{
        background: `linear-gradient(135deg, hsl(${hue} 55% 38%), hsl(${hue + 40} 55% 14%))`,
      }}
    >
      {post.imageUrl && <img src={post.imageUrl} alt="" loading="lazy" />}
      <span>
        {post.title} di {post.author}
      </span>
    </a>
  );
}

export default PostCard;
