import { Download, Search, Upload } from 'lucide-react';
import { Link, useLocation } from 'react-router';
import { useAuth } from '../auth';
import { TextField } from './ui';
import { UserMenu } from './UserMenu';
import logoImg from '../assets/logo.png';

export function Navbar() {
  const { user, logout } = useAuth();
  const { pathname } = useLocation();
  const onAuthPage = pathname === '/accedi';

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
        >
          <Upload size={22} />
        </button>
      </div>
      <div className="navbar__actions">
        <a className="btn btn--primary" href="#">
          Scarica Client <Download size={14} aria-hidden />
        </a>
        {user ? (
          <UserMenu nickname={user.nickname} onLogout={logout} />
        ) : (
          !onAuthPage && (
            <Link
              className="btn btn--ghost"
              style={{ textTransform: 'none' }}
              to="/accedi"
            >
              <strong aria-hidden>G</strong> Continua con Google
            </Link>
          )
        )}
      </div>
    </header>
  );
}
