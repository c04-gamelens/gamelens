import { usePosts, useStats } from '../api';
import { PostCard } from './PostCard';
import { Button } from '../components/ui';

export function HomePage({ isVisitor, onRegister }: { isVisitor: boolean; onRegister: () => void }) {
  const posts = usePosts();
  const stats = useStats();

  return (
    <main className="container">
      {isVisitor && (
        <section className="banner">
          <div>
            <h1>Condividi i tuoi momenti di gioco</h1>
            <Button onClick={onRegister}>Registrati</Button>
          </div>
          {stats.data && (
            <dl className="stats">
              <div><dt>Utenti</dt><dd>{stats.data.users.toLocaleString('it-IT')}</dd></div>
              <div><dt>Post</dt><dd>{stats.data.posts.toLocaleString('it-IT')}</dd></div>
              <div><dt>Giochi</dt><dd>{stats.data.games.toLocaleString('it-IT')}</dd></div>
            </dl>
          )}
        </section>
      )}
      <h2>Post recenti</h2>
      {posts.isPending ? <p>Caricamento…</p>
        : posts.isError ? <p role="alert">Impossibile caricare i post. Ricarica la pagina.</p>
        : <div className="grid">{posts.data.map((p) => <PostCard key={p.id} post={p} />)}</div>}
    </main>
  );
}
