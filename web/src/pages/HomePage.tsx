import { Link } from 'react-router';
import { usePosts, useStats } from '../api';
import { useAuth } from '../auth';
import { PostCard } from '../components/postcard';
import { QueryState } from '../components/QueryState';

function Banner() {
  const stats = useStats();
  return (
    <section className="banner">
      <div>
        <h1>Condividi i tuoi momenti di gioco</h1>
        <Link className="btn btn--primary" to="/login">
          Registrati
        </Link>
      </div>
      <QueryState
        query={stats}
        isEmpty={(s) => s === null}
        emptyText="Statistiche non disponibili."
      >
        {(s) => (
          <dl className="stats">
            <div>
              <dt>Utenti</dt>
              <dd>{s.users}</dd>
            </div>
            <div>
              <dt>Post</dt>
              <dd>{s.posts}</dd>
            </div>
            <div>
              <dt>Giochi</dt>
              <dd>{s.games}</dd>
            </div>
          </dl>
        )}
      </QueryState>
    </section>
  );
}

export function HomePage() {
  const { user } = useAuth();
  const posts = usePosts();
  return (
    <main className="container">
      {!user && <Banner />}
      <h2>Post recenti</h2>
      <QueryState
        query={posts}
        isEmpty={(p) => p.length === 0}
        emptyText="Nessun post, per ora."
      >
        {(list) => (
          <div className="grid">
            {list.map((p) => (
              <PostCard key={p.id} post={p} />
            ))}
          </div>
        )}
      </QueryState>
    </main>
  );
}
