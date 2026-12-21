import type { User } from '../api';
import { Button, TextField } from './ui';

type Props = {
  user: User | null;
  onLogin: () => void;
  onRegister: () => void;
  onLogout: () => void;
};

export function Navbar({ user, onLogin, onRegister, onLogout }: Props) {
  return (
    <header className="navbar">
      <a className="logo" href="/">
        GameLens
      </a>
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
            <Button onClick={onLogout}>Esci</Button>
          </>
        ) : (
          <>
            <Button variant="ghost" onClick={onLogin}>
              Accedi
            </Button>
            <Button onClick={onRegister}>Registrati</Button>
          </>
        )}
      </div>
    </header>
  );
}
