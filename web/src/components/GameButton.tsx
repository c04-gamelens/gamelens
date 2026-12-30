import { Link } from 'react-router';
import '../styles/GameButton.css';

type Props = { id: number; nome: string; image: string | null };

export function GameButton({ id, nome, image }: Props) {
  return (
    <Link
      to={`/videogiochi/${id}`}
      className="game-btn"
      aria-label={`Vai al gioco ${nome}`}
    >
      {image && (
        <i
          className="game-btn__bg"
          style={{ backgroundImage: `url("${image}")` }}
          aria-hidden
        />
      )}
      <span className="game-btn__name">{nome}</span>
      <span className="game-btn__go">Vai al gioco</span>
    </Link>
  );
}
