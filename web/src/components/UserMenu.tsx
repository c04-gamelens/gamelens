import { Link } from 'react-router';
import { useCloseMenu } from '../hooks/useCloseMenu';
import { Avatar } from './Avatar';

import type { User } from '../api';

type Props = { user: User; onLogout: () => void };

export function UserMenu({ user, onLogout }: Props) {
  const ref = useCloseMenu('a, button');

  return (
    <details className="user-menu" ref={ref}>
      <summary className="user">
        {user.nickname} <Avatar name={user.nickname} />
      </summary>
      <div className="user-menu__panel">
        <Link to={`/utenti/${user.account_id}`}>Il mio profilo</Link>
        <Link to="/impostazioni">Impostazioni</Link>
        <button type="button" onClick={onLogout}>
          Logout
        </button>
      </div>
    </details>
  );
}
