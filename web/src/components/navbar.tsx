import { Download, Search, Upload } from 'lucide-react';
import { Link, useLocation } from 'react-router';
import { useAuth } from '../auth';
import { TextField } from './ui';
import { UserMenu } from './UserMenu';
import logoImg from '../assets/logo.png';
import { useCarica } from './CaricaScatto';

export function Navbar() {
  const { user, logout } = useAuth();
  const carica = useCarica();
  const { pathname } = useLocation();
  const onAuthPage = pathname === '/accedi' || pathname === '/registrati';

  return (
    <header className="navbar">
      <Link className="logo" to="/">
        <img src={logoImg} alt="Gamelens" />
      </Link>
      <div className="navbar__search" role="search">
        <div className="search">
          <Search aria-hidden />
          <TextField
            label="Cerca"
            type="search"
            placeholder="Cerca videogioco..."
          />
        </div>
        <button
          type="button"
          className="icon-btn"
          aria-label="Carica uno scatto"
          onClick={carica}
        >
          <Upload size={22} />
        </button>
      </div>
      <div className="navbar__actions">
        <a className="btn btn--primary" href="#">
          Scarica Client <Download size={14} aria-hidden />
        </a>
        {user ? (
          <UserMenu user={user} onLogout={logout} />
        ) : (
          !onAuthPage && (
            <>
              <Link className="link-upper" to="/accedi">
                Accedi
              </Link>
              <Link className="btn btn--ghost" to="/registrati">
                Registrati
              </Link>
            </>
          )
        )}
      </div>
    </header>
  );
}
