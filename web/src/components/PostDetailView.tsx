import { Maximize, X } from 'lucide-react';
import { useEffect, useRef, type CSSProperties } from 'react';
import { Link } from 'react-router';
import { usePost, type PostDetail } from '../api';
import { ApiError } from '../api/http';
import { Avatar } from './Avatar';

function Capture({ post }: { post: PostDetail }) {
  return (
    <div
      className="post__capture"
      style={{ '--hue': (post.post_id * 47) % 360 } as CSSProperties}
    >
      {post.cloudinary_url && (
        <img src={post.cloudinary_url} alt={post.titolo} />
      )}
    </div>
  );
}

function Detail({ post }: { post: PostDetail }) {
  const dialog = useRef<HTMLDialogElement>(null);
  return (
    <>
      <article className="post">
        <div className="post__media">
          <Capture post={post} />
          <button
            type="button"
            className="icon-btn post__expand"
            aria-label="Schermo intero"
            onClick={() => dialog.current?.showModal()}
          >
            <Maximize size={26} />
          </button>
        </div>
        <div className="post__info">
          <Link
            className="post__author"
            to={`/utenti/${post.autore.account_id}`}
          >
            <Avatar name={post.autore.nickname} /> {post.autore.nickname}
          </Link>
          <h1>{post.titolo}</h1>
          <p className="post__game">{post.videogioco.nome}</p>
          {post.descrizione && <p className="post__desc">{post.descrizione}</p>}
          <time className="post__date" dateTime={post.data_pubblicazione}>
            {new Date(post.data_pubblicazione).toLocaleDateString('it-IT')}
          </time>
        </div>
      </article>

      <dialog
        ref={dialog}
        className="fullscreen"
        aria-label="Cattura a schermo intero"
        onClick={(e) => {
          if (e.target === e.currentTarget) dialog.current?.close();
        }}
      >
        <button
          type="button"
          className="icon-btn fullscreen__close"
          aria-label="Chiudi"
          onClick={() => dialog.current?.close()}
        >
          <X size={28} />
        </button>
        <Capture post={post} />
      </dialog>
    </>
  );
}

export function PostDetailView({ postId }: { postId: number }) {
  const query = usePost(postId);
  const section = useRef<HTMLElement>(null);

  useEffect(() => {
    section.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }, [postId]);

  const notFound =
    !Number.isInteger(postId) ||
    (query.error instanceof ApiError && query.error.status === 404);

  return (
    <section ref={section} className="post-open">
      <Link
        className="icon-btn post-open__close"
        to="/"
        aria-label="Chiudi il post"
      >
        <X size={24} />
      </Link>
      {notFound ? (
        <p className="gl-state" role="alert">
          Post non trovato.
        </p>
      ) : query.isPending ? (
        <p className="gl-state" role="status">
          Caricamento…
        </p>
      ) : query.isError ? (
        <div className="gl-state" role="alert">
          <p>Impossibile caricare il post.</p>
          <button
            type="button"
            className="gl-btn gl-btn--outline"
            onClick={() => query.refetch()}
          >
            Riprova
          </button>
        </div>
      ) : (
        <Detail post={query.data} />
      )}
    </section>
  );
}
