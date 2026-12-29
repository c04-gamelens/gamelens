type Props = { name: string; src?: string | null };

export function Avatar({ name, src }: Props) {
  return (
    <span className="avatar" aria-hidden>
      {name.charAt(0).toUpperCase()}
      {src && (
        <img
          key={src}
          src={src}
          alt=""
          onError={(e) => (e.currentTarget.hidden = true)}
        />
      )}
    </span>
  );
}
