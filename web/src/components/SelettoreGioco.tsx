import { useId, useState, type KeyboardEvent } from 'react';
import { useGames, type Gioco } from '../api';

type Props = {
  valore: Gioco | null;
  onChange: (gioco: Gioco | null) => void;
  errore?: string;
};

export function SelettoreGioco({ valore, onChange, errore }: Props) {
  const id = useId();
  const giochi = useGames();
  const [testo, setTesto] = useState('');
  const [aperto, setAperto] = useState(false);
  const [attivo, setAttivo] = useState(0);

  const trovati = (giochi.data ?? []).filter((g) =>
    g.nome.toLowerCase().includes(testo.trim().toLowerCase())
  );

  const scegli = (g: Gioco) => {
    onChange(g);
    setTesto('');
    setAperto(false);
  };

  const onKeyDown = (e: KeyboardEvent) => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      setAperto(true);
      const passo = e.key === 'ArrowDown' ? 1 : -1;
      setAttivo((i) =>
        Math.max(0, Math.min(trovati.length - 1, i + (aperto ? passo : 0)))
      );
    } else if (e.key === 'Enter' && aperto) {
      e.preventDefault(); // non invia il modulo
      if (trovati[attivo]) scegli(trovati[attivo]);
    } else if (e.key === 'Escape' && aperto) {
      e.preventDefault(); // chiude la tendina, non il modale
      setAperto(false);
    }
  };

  return (
    <div className="gl-field selettore">
      <label htmlFor={id}>Videogioco</label>
      <input
        id={id}
        className="gl-input"
        role="combobox"
        aria-expanded={aperto}
        aria-controls={`${id}-lista`}
        aria-activedescendant={
          aperto && trovati[attivo] ? `${id}-${attivo}` : undefined
        }
        aria-invalid={!!errore}
        aria-describedby={errore ? `${id}-err` : undefined}
        autoComplete="off"
        placeholder="Cerca e seleziona un gioco"
        value={aperto ? testo : (valore?.nome ?? testo)}
        onFocus={() => setAperto(true)}
        onClick={() => setAperto(true)}
        onBlur={() => setAperto(false)}
        onKeyDown={onKeyDown}
        onChange={(e) => {
          setTesto(e.target.value);
          setAttivo(0);
          setAperto(true);
          if (valore) onChange(null);
        }}
      />
      {aperto && (
        <ul id={`${id}-lista`} className="selettore__lista" role="listbox">
          {trovati.map((g, i) => (
            <li
              key={g.igdb_id}
              id={`${id}-${i}`}
              role="option"
              aria-selected={i === attivo}
              // mousedown: la scelta avviene prima del blur
              onMouseDown={(e) => {
                e.preventDefault();
                scegli(g);
              }}
            >
              {g.nome}
            </li>
          ))}
          {trovati.length === 0 && (
            <li className="selettore__vuoto">
              {giochi.isPending
                ? 'Caricamento…'
                : giochi.isError
                  ? 'Elenco dei giochi non disponibile.'
                  : 'Nessun gioco trovato.'}
            </li>
          )}
        </ul>
      )}
      {errore && (
        <span id={`${id}-err`} className="gl-error">
          {errore}
        </span>
      )}
    </div>
  );
}
