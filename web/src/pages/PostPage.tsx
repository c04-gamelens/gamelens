import { Maximize, X } from 'lucide-react';
import { useRef, type CSSProperties } from 'react';
import { Link, useParams } from 'react-router';
import { usePost, type PostDetail } from '../api';
import { ApiError } from '../api/http';
import { Avatar } from '../components/Avatar';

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

export function PostPage() {
  const { id } = useParams();
  const postId = Number(id);
  const query = usePost(postId);
  const dialog = useRef<HTMLDialogElement>(null);

  const notFound =
    !Number.isInteger(postId) ||
    (query.error instanceof ApiError && query.error.status === 404);

  if (notFound) {
    return (
      <main className="container">
        <p className="gl-state" role="alert">
          Post non trovato. <Link to="/">Torna alla home</Link>
        </p>
      </main>
    );
  }
  if (query.isPending) {
    return (
      <main className="container">
        <p className="gl-state" role="status">
          Caricamento…
        </p>
      </main>
    );
  }
  if (query.isError) {
    return (
      <main className="container">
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
      </main>
    );
  }

  const post = query.data;
  return (
    <main className="container">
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
    </main>
  );
}
