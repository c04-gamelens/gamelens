import type { CSSProperties } from 'react';
import { Link } from 'react-router';
import { useImageColors } from '../hooks/useImageColors';
import { gameColors, type Palette } from './gameColors';
import '../styles/GameButton.css';

type Props = { id: number; nome: string; image: string | null };

export function GameButton({ id, nome, image }: Props) {
  const scelta = gameColors(nome);
  // La cattura viene analizzata solo se il gioco non ha una palette
  const hues = useImageColors(scelta ? null : image);
  const [h1, h2] = hues ?? [(id * 47) % 360, (id * 47 + 40) % 360];
  const [base, glow, accent]: Palette = scelta ?? [
    `hsl(${h1} 70% 28%)`,
    `hsl(${h2} 75% 42%)`,
    `hsl(${h1} 60% 38%)`,
  ];

  return (
    <Link
      to={`/videogiochi/${id}`}
      className="game-btn"
      style={
        { '--base': base, '--glow': glow, '--accent': accent } as CSSProperties
      }
      aria-label={`Vai al gioco ${nome}`}
    >
      <span className="game-btn__name">{nome}</span>
      <span className="game-btn__go">Vai al gioco</span>
    </Link>
  );
}
