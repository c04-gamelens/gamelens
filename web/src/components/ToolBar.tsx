import { ChevronDown } from 'lucide-react';
import { useState, type ReactNode } from 'react';
import { useCloseMenu } from '../hooks/useCloseMenu';

const genres = [
  'Sparatutto',
  'Azione',
  'Avventura',
  'Gioco di Ruolo',
  'Survival',
  'Battle Royale',
];
const sorts = ['dai più recenti', 'dai più apprezzati'];

type MenuProps = { label: string; closeOn?: string; children: ReactNode };

function Menu({ label, closeOn, children }: MenuProps) {
  const ref = useCloseMenu(closeOn);
  return (
    <details className="menu" ref={ref}>
      <summary>
        {label} <ChevronDown size={14} aria-hidden />
      </summary>
      <div className="menu__panel">{children}</div>
    </details>
  );
}

export function Toolbar() {
  const [sort, setSort] = useState(sorts[0]);

  return (
    <div className="toolbar">
      <Menu label={`Ordina: ${sort}`} closeOn="label">
        {sorts.map((s) => (
          <label key={s}>
            <input
              type="radio"
              name="ordine"
              checked={s === sort}
              onChange={() => setSort(s)}
            />{' '}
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
