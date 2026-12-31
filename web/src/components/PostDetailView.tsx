import { Bookmark, Maximize, Share2, TriangleAlert, X } from 'lucide-react';
import { useEffect, useRef, useState, type CSSProperties } from 'react';
import { Link } from 'react-router';
import { usePost, type PostDetail } from '../api';
import { ApiError } from '../api/http';
import { Avatar } from './Avatar';
import { GameButton } from './GameButton';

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

function Detail({ post, closeTo }: { post: PostDetail; closeTo: string }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [saved, setSaved] = useState(false);
  const profile = `/utenti/${post.autore.account_id}`;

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
          <div className="post__head">
            <div className="post__who">
              <Link to={profile} tabIndex={-1} aria-hidden>
                <Avatar name={post.autore.nickname} />
              </Link>
              <div className="post__names">
                <Link className="post__author" to={profile}>
                  {post.autore.nickname}
                </Link>
              </div>
            </div>
            <div className="post__actions">
              <button
                type="button"
                className="icon-btn"
                aria-label={
                  saved ? 'Rimuovi dai preferiti' : 'Salva nei preferiti'
                }
                aria-pressed={saved}
                onClick={() => setSaved((s) => !s)}
              >
                <Bookmark
                  size={26}
                  fill={saved ? 'currentColor' : 'none'}
                  aria-hidden
                />
              </button>
              <button type="button" className="icon-btn" aria-label="Condividi">
                <Share2 size={26} aria-hidden />
              </button>
              <Link
                className="icon-btn"
                to={closeTo}
                aria-label="Chiudi il post"
              >
                <X size={26} aria-hidden />
              </Link>
            </div>
          </div>

          <div className="post__title">
            <h1>{post.titolo}</h1>
            <time className="post__date" dateTime={post.data_pubblicazione}>
              {new Date(post.data_pubblicazione).toLocaleDateString('it-IT')}
            </time>
          </div>
          {post.descrizione && <p className="post__desc">{post.descrizione}</p>}

          <div className="post__foot">
            <GameButton
              id={post.videogioco.videogioco_id}
              nome={post.videogioco.nome}
              image={post.cloudinary_url}
            />
            <button type="button" className="post__report">
              <TriangleAlert size={16} aria-hidden /> Segnala
            </button>
          </div>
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

type Props = { postId: number; closeTo?: string };

export function PostDetailView({ postId, closeTo = '/' }: Props) {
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
      {/* Quando il post è visibile, la X è insieme alle altre icone */}
      {(notFound || !query.data) && (
        <Link
          className="icon-btn post-open__close"
          to={closeTo}
          aria-label="Chiudi il post"
        >
          <X size={24} />
        </Link>
      )}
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
        <Detail key={query.data.post_id} post={query.data} closeTo={closeTo} />
      )}
    </section>
  );
}
