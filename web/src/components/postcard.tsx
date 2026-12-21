interface PostCardProps {
  post: {
    id: string | number;
    title?: string;
    name?: string;
  };
}

export function PostCard({ post }: PostCardProps) {
  return (
    <article className="card">
      <h3>{post.title ?? post.name ?? `Post #${post.id}`}</h3>
    </article>
  );
}
