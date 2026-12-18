import { useRandomGames } from '../hooks/useRandomGames';
import type { Game } from '../types/game';
import '../styles/RandomGames.css';

// IGDB restituisce URL protocol-relative e in bassa risoluzione (t_thumb)
const coverUrl = (game: Game): string | null =>
  game.cover?.url
    ? `https:${game.cover.url.replace('t_thumb', 't_cover_big')}`
    : null;

const releaseYear = (game: Game): string =>
  game.first_release_date
    ? String(new Date(game.first_release_date * 1000).getFullYear())
    : 'N/D';

function GameCard({ game }: { game: Game }) {
  const cover = coverUrl(game);
  return (
    <li className="game">
      {cover ? (
        <img
          className="game__cover"
          src={cover}
          alt={`Copertina di ${game.name}`}
          loading="lazy"
        />
      ) : (
        <div className="game__cover game__cover--empty" aria-hidden="true">
          Nessuna copertina
        </div>
      )}
      <div className="game__body">
        <h2 className="game__title">{game.name}</h2>
        <p className="game__meta">
          {releaseYear(game)}
          {game.rating != null && ` · ${Math.round(game.rating)}/100`}
        </p>
        {game.genres && game.genres.length > 0 && (
          <p className="game__genres">
            {game.genres.map((g) => g.name).join(', ')}
          </p>
        )}
      </div>
    </li>
  );
}

export default function RandomGames() {
  const { games, loading, error, refetch } = useRandomGames(100);

  return (
    <main className="page">
      <header className="page__header">
        <h1>Dieci giochi a caso</h1>
        <button className="btn" onClick={() => refetch()} disabled={loading}>
          {loading ? 'Caricamento…' : 'Estrai di nuovo'}
        </button>
      </header>

      {error && (
        <div className="notice notice--error" role="alert">
          <p>{error}</p>
          <p>
            Controlla che il backend sia attivo e che CORS consenta questa
            origine.
          </p>
          <button className="btn" onClick={() => refetch()} disabled={loading}>
            Riprova
          </button>
        </div>
      )}

      {loading && !error && (
        <ul className="grid" aria-busy="true" aria-label="Caricamento giochi">
          {Array.from({ length: 100 }, (_, i) => (
            <li key={i} className="game game--skeleton" />
          ))}
        </ul>
      )}

      {!loading && !error && games.length === 0 && (
        <p className="notice">Il backend non ha restituito nessun gioco.</p>
      )}

      {!loading && !error && games.length > 0 && (
        <ul className="grid">
          {games.map((g) => (
            <GameCard key={g.id} game={g} />
          ))}
        </ul>
      )}
    </main>
  );
}
