import { Link } from 'react-router';
import { useAuth } from '../auth';
import { Button, TextField } from './ui';

export function Navbar() {
  const { user, logout } = useAuth();
  return (
    <header className="navbar">
      <Link className="logo" to="/">
        GameLens
      </Link>
      <div className="navbar__search" role="search">
        <TextField
          label="Cerca"
          hideLabel
          type="search"
          placeholder="Cerca post o giochi"
        />
      </div>
      <div className="navbar__actions">
        <a className="btn btn--ghost" href="#">
          Scarica il client
        </a>
        {user ? (
          <>
            <Button variant="ghost">{user.name}</Button>
            <Button onClick={logout}>Esci</Button>
          </>
        ) : (
          <>
            <Link className="btn btn--ghost" to="/login">
              Accedi
            </Link>
            <Link className="btn btn--primary" to="/login">
              Registrati
            </Link>
          </>
        )}
      </div>
    </header>
  );
}
