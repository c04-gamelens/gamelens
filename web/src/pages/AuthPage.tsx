import { Link, Navigate } from 'react-router';
import logoImg from '../assets/logo.png';
import { useAuth } from '../auth';
import { Button } from '../components/ui';

export function AuthPage({ mode }: { mode: 'accedi' | 'registrati' }) {
  const { user, login } = useAuth();
  if (user) return <Navigate to="/" replace />;
  const isLogin = mode === 'accedi';

  return (
    <main className="container auth">
      <div className="auth__card">
        <img className="auth__logo" src={logoImg} alt="Gamelens" />
        <Button onClick={login}>
          {isLogin ? 'Accedi con Google' : 'Registrati con Google'}
        </Button>
        <p>
          {isLogin ? 'Non hai ancora un account? ' : 'Hai già un account? '}
          <Link to={isLogin ? '/registrati' : '/accedi'}>
            {isLogin ? 'Registrati' : 'Accedi'}
          </Link>
        </p>
      </div>
    </main>
  );
}
