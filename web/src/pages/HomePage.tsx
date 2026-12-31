import type { CSSProperties } from 'react';
import { Bookmark, ImageIcon, Upload } from 'lucide-react';
import { usePosts, useStats, type Post } from '../api';
import { useAuth } from '../auth';
import { BANNER_IMG } from '../demo';
import { Avatar } from '../components/Avatar';
import { PostCard } from './PostCard';
import { PostDetailView } from '../components/PostDetailView';
import { QueryState } from '../components/QueryState';
import { Toolbar } from '../components/ToolBar';
import { useCarica } from '../components/CaricaScatto';
import { Link, useParams } from 'react-router';

function Banner() {
  const { user } = useAuth();
  const carica = useCarica();
  const stats = useStats(user ? 'me' : 'global');
  const labels = user
    ? ['Giochi', 'Scatti', 'Badge']
    : ['Giochi fotografati', 'Scatti degli utenti', 'Badge assegnati'];

  return (
    <section
      className="banner"
      style={{ '--banner-img': `url(${BANNER_IMG})` } as CSSProperties}
    >
      <div className="banner__who">
        {user && <Avatar name={user.nickname} />}
        <p>
          <small>{user ? 'Bentornato' : 'Benvenuto'}</small>
          <strong>{user ? user.nickname : 'Visitatore'}</strong>
        </p>
      </div>
      <QueryState
        query={stats}
        emptyText="Statistiche non disponibili."
        loading={<p role="status">Carico le statistiche…</p>}
      >
        {(s) => (
          <dl className="stats">
            <div className="stat--games">
              <dt>{labels[0]}</dt>
              <dd>{s.games}</dd>
            </div>
            <div className="stat--shots">
              <dt>{labels[1]}</dt>
              <dd>{s.shots}</dd>
            </div>
            <div className="stat--badges">
              <dt>{labels[2]}</dt>
              <dd>{s.badges ?? '—'}</dd>
            </div>
          </dl>
        )}
      </QueryState>
      {user && (
        <nav className="banner__actions" aria-label="Azioni utente">
          <button type="button" onClick={carica}>
            <Upload size={18} aria-hidden /> Carica
          </button>
          <Link to="/preferiti">
            <Bookmark size={18} aria-hidden /> Preferiti
          </Link>
          <Link to="/scatti">
            <ImageIcon size={18} aria-hidden /> Scatti
          </Link>
        </nav>
      )}
    </section>
  );
}

// Il feed riparte dal post successivo a quello aperto
function continuation(list: Post[], openId: number): Post[] {
  const i = list.findIndex((p) => p.post_id === openId);
  return i === -1 ? list : [...list.slice(i + 1), ...list.slice(0, i)];
}

export function HomePage() {
  const posts = usePosts();
  const { id } = useParams();
  const openId = id === undefined ? null : Number(id);

  return (
    <main className="home">
      <Banner />
      <div className="container">
        <Toolbar />
        {openId !== null && <PostDetailView postId={openId} />}
        <QueryState query={posts} emptyText="Nessun post, per ora.">
          {(all) => (
            <div className="grid">
              {(openId === null ? all : continuation(all, openId)).map((p) => (
                <PostCard key={p.post_id} post={p} />
              ))}
            </div>
          )}
        </QueryState>
      </div>
    </main>
  );
}
