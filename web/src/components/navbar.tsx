import { Download, Search, Upload } from 'lucide-react';
import { Link, useLocation } from 'react-router';
import { useAuth } from '../auth';
import { Avatar } from './Avatar';
import { TextField } from './ui';
import logoImg from '../assets/logo.png';

export function Navbar() {
  const { user, logout } = useAuth();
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
        >
          <Upload size={22} />
        </button>
      </div>
      <div className="navbar__actions">
        <a className="btn btn--primary" href="#">
          Scarica Client <Download size={14} aria-hidden />
        </a>
        {user ? (
          <details className="menu user-menu">
            <summary className="user">
              {user.name} <Avatar name={user.name} />
            </summary>
            <div className="menu__panel user-menu__panel">
              <Link to="/piattaforme">Collega piattaforme esterne</Link>
              <Link to="/impostazioni">Impostazioni</Link>
              <button type="button" onClick={logout}>
                Logout
              </button>
            </div>
          </details>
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
