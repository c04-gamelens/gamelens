export function Avatar({ name }: { name: string }) {
  return (
    <span className="avatar" aria-hidden>
      {name.charAt(0).toUpperCase()}
    </span>
  );
}
