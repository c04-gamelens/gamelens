import { ChevronDown } from 'lucide-react';
import type { ReactNode } from 'react';

const genres = [
  'Sparatutto',
  'Azione',
  'Avventura',
  'Gioco di Ruolo',
  'Survival',
  'Battle Royale',
];
const sorts = ['dai più recenti', 'dai più apprezzati'];

function Menu({ label, children }: { label: string; children: ReactNode }) {
  return (
    <details className="menu">
      <summary>
        {label} <ChevronDown size={14} aria-hidden />
      </summary>
      <div className="menu__panel">{children}</div>
    </details>
  );
}

export function Toolbar() {
  return (
    <div className="toolbar">
      <Menu label="Ordina: dai più recenti">
        {sorts.map((s) => (
          <label key={s}>
            <input type="radio" name="ordine" defaultChecked={s === sorts[0]} />{' '}
            {s}
          </label>
        ))}
      </Menu>
      <Menu label="Filtri">
        <details>
          <summary>Genere</summary>
          {genres.map((g) => (
            <label key={g}>
              <input type="checkbox" /> {g}
            </label>
          ))}
        </details>
        <details>
          <summary>Badge</summary>
          <p>Elenco in arrivo</p>
        </details>
      </Menu>
    </div>
  );
}
