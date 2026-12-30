import { useState, type CSSProperties } from 'react';
import { Pencil, Trash2 } from 'lucide-react';
import { Link, useParams } from 'react-router';
import { useProfile, type Post, type Profilo } from '../api';
import { useAuth } from '../auth';
import { Avatar } from '../components/Avatar';
import { ConfermaElimina } from '../components/ConfermaElimina';
import { QueryState } from '../components/QueryState';
import { BANNER_PROFILO } from '../demo';
import { PostCard } from './PostCard';
import { Camera, Settings } from 'lucide-react';
import { useCarica } from '../components/CaricaScatto';
import { Button } from '../components/ui';

function Contenuto({ utente, posts }: Profilo) {
  const { user } = useAuth();
  const carica = useCarica();
  const [daEliminare, setDaEliminare] = useState<Post | null>(null);
  const isOwner = user?.account_id === utente.account_id;

  return (
    <>
      <header
        className="profilo"
        style={{ '--banner-img': `url("${BANNER_PROFILO}")` } as CSSProperties}
      >
        <Avatar name={utente.nickname} src={utente.avatar} />
        <div className="profilo__info">
          <h1>{utente.nickname}</h1>
          {utente.biografia && <p>{utente.biografia}</p>}
          <span className="profilo__stat">
            <Camera size={14} aria-hidden />
            {posts.length} {posts.length === 1 ? 'scatto' : 'scatti'}
          </span>
        </div>
        {isOwner && (
          <Button
            variant="outline"
            className="profilo__carica"
            onClick={carica}
          >
            Carica scatto
          </Button>
        )}
        {isOwner && (
          <Link
            to={`/utenti/${utente.account_id}/modifica`}
            className="gl-btn profilo__modifica"
          >
            Modifica Profilo
            <Settings size={15} aria-hidden />
          </Link>
        )}
      </header>

      <section className="container" aria-label="Post pubblicati">
        {posts.length === 0 ? (
          <p className="gl-state">
            {isOwner
              ? 'Non hai ancora pubblicato scatti.'
              : 'Nessuno scatto pubblicato, per ora.'}
          </p>
        ) : (
          <div className="grid">
            {posts.map((p) => (
              <div key={p.post_id} className="post-item">
                <PostCard post={p} to={`/post/${p.post_id}`} />
                {isOwner && (
                  <div className="post-item__azioni">
                    <Link
                      to={`/post/${p.post_id}/modifica`}
                      aria-label={`Modifica ${p.descrizione || 'post'}`}
                    >
                      <Pencil size={16} aria-hidden />
                    </Link>
                    <button
                      type="button"
                      aria-label={`Elimina ${p.descrizione || 'post'}`}
                      onClick={() => setDaEliminare(p)}
                    >
                      <Trash2 size={16} aria-hidden />
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </section>

      {daEliminare && (
        <ConfermaElimina
          post={daEliminare}
          onClose={() => setDaEliminare(null)}
        />
      )}
    </>
  );
}

export function ProfiloPage() {
  const id = Number(useParams().id);
  const profilo = useProfile(id);

  return (
    <main>
      <QueryState query={profilo} emptyText="Profilo non trovato.">
        {(p) => <Contenuto key={p.utente.account_id} {...p} />}
      </QueryState>
    </main>
  );
}
