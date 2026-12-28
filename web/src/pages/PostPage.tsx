import {
  Bookmark,
  Download,
  Maximize,
  Share2,
  TriangleAlert,
  X,
} from 'lucide-react';
import { useRef, useState, type CSSProperties } from 'react';
import { Link, useParams } from 'react-router';
import { isNotFound, usePost, type PostDetail } from '../api';
import { Avatar } from '../components/Avatar';
import './PostPage.css';

function Capture({ post }: { post: PostDetail }) {
  return (
    <div
      className="pd-capture"
      style={{ '--hue': (post.post_id * 47) % 360 } as CSSProperties}
    >
      {post.cloudinary_url && (
        <img src={post.cloudinary_url} alt={post.titolo} />
      )}
    </div>
  );
}

function Dettaglio({ post }: { post: PostDetail }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [copiato, setCopiato] = useState(false);

  const condividi = async () => {
    try {
      await navigator.clipboard.writeText(location.href);
      setCopiato(true);
    } catch {
      /* appunti non disponibili */
    }
  };

  return (
    <main className="container">
      <article className="pd">
        <div className="pd-media">
          <Capture post={post} />
          <div className="pd-tools">
            {post.cloudinary_url && (
              <a
                href={post.cloudinary_url}
                download
                aria-label="Scarica cattura"
              >
                <Download size={30} />
              </a>
            )}
            <button
              type="button"
              aria-label="Schermo intero"
              onClick={() => dialog.current?.showModal()}
            >
              <Maximize size={28} />
            </button>
          </div>
        </div>

        <div className="pd-info">
          <header className="pd-head">
            <Link
              className="pd-author"
              to={`/utenti/${post.autore.account_id}`}
            >
              <Avatar name={post.autore.nickname} />
              <span>
                <strong>{post.autore.nickname}</strong>
                <span className="pd-game">{post.videogioco.nome}</span>
              </span>
            </Link>
            <div className="pd-actions">
              <button
                type="button"
                disabled
                title="In arrivo"
                aria-label="Salva"
              >
                <Bookmark fill="currentColor" />
              </button>
              <button type="button" aria-label="Copia link" onClick={condividi}>
                <Share2 />
              </button>
            </div>
          </header>
          <p className="pd-copied" role="status">
            {copiato && 'Link copiato'}
          </p>

          <h1>{post.titolo}</h1>
          {post.descrizione && <p className="pd-desc">{post.descrizione}</p>}

          <footer className="pd-foot">
            <time dateTime={post.data_pubblicazione}>
              {new Date(post.data_pubblicazione).toLocaleDateString('it-IT', {
                day: '2-digit',
                month: '2-digit',
                year: 'numeric',
              })}
            </time>
            <button
              type="button"
              className="pd-report"
              disabled
              title="In arrivo"
            >
              <TriangleAlert size={16} /> Segnala
            </button>
          </footer>
        </div>
      </article>

      <dialog
        ref={dialog}
        className="pd-full"
        aria-label="Cattura a schermo intero"
        onClick={(e) => {
          // chiude cliccando fuori dall’immagine
          if (!(e.target instanceof HTMLImageElement)) dialog.current?.close();
        }}
      >
        <button
          type="button"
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

function Stato({
  children,
  role = 'alert',
}: {
  children: React.ReactNode;
  role?: string;
}) {
  return (
    <main className="container">
      <div className="gl-state" role={role}>
        {children}
      </div>
    </main>
  );
}

export function PostPage() {
  const postId = Number(useParams().id);
  const query = usePost(postId);

  if (!Number.isInteger(postId) || isNotFound(query.error))
    return (
      <Stato>
        <p>Post non trovato.</p>
        <Link to="/">Torna alla home</Link>
      </Stato>
    );
  if (query.isPending) return <Stato role="status">Caricamento…</Stato>;
  if (query.isError)
    return (
      <Stato>
        <p>Impossibile caricare il post.</p>
        <button
          type="button"
          className="gl-btn gl-btn--outline"
          onClick={() => query.refetch()}
        >
          Riprova
        </button>
      </Stato>
    );
  return <Dettaglio key={query.data.post_id} post={query.data} />;
}
