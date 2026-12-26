import { Link } from 'react-router';
import { useCloseMenu } from '../hooks/useCloseMenu';
import { Avatar } from './Avatar';

type Props = { nickname: string; onLogout: () => void };

export function UserMenu({ nickname, onLogout }: Props) {
  const ref = useCloseMenu('a, button');

  return (
    <details className="user-menu" ref={ref}>
      <summary className="user">
        {nickname} <Avatar name={nickname} />
      </summary>
      <div className="user-menu__panel">
        <Link to="/piattaforme">Collega piattaforme esterne</Link>
        <Link to="/impostazioni">Impostazioni</Link>
        <button type="button" onClick={onLogout}>
          Logout
        </button>
      </div>
    </details>
  );
}
