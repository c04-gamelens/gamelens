import { Bookmark, ImageIcon, Upload } from 'lucide-react';
import { usePosts, useStats } from '../api';
import { useAuth } from '../auth';
import { Avatar } from '../components/Avatar';
import { PostCard } from './PostCard';
import { QueryState } from '../components/QueryState';
import { Toolbar } from '../components/ToolBar';

function Banner() {
  const { user } = useAuth();
  const stats = useStats(user ? 'me' : 'global');
  const labels = user
    ? ['Giochi', 'Scatti', 'Badge']
    : ['Giochi fotografati', 'Scatti degli utenti', 'Badge assegnati'];

  return (
    <section className="banner">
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
        <div className="banner__actions">
          <button type="button">
            <Upload size={18} /> Carica
          </button>
          <button type="button">
            <Bookmark size={18} /> Preferiti
          </button>
          <button type="button">
            <ImageIcon size={18} /> Scatti
          </button>
        </div>
      )}
    </section>
  );
}

export function HomePage() {
  const posts = usePosts();
  return (
    <main className="container">
      <Banner />
      <Toolbar />
      <QueryState
        query={posts}
        emptyText="Nessun post, per ora."
      >
        {(list) => (
          <div className="grid">
            {list.map((p) => (
              <PostCard key={p.post_id} post={p} />
            ))}
          </div>
        )}
      </QueryState>
    </main>
  );
}
