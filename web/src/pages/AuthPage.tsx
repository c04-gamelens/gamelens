import { Navigate } from 'react-router';
import logoImg from '../assets/logo.png';
import { useAuth } from '../auth';
import { Button } from '../components/ui';

export function AuthPage() {
  const { user, login } = useAuth();
  if (user) return <Navigate to="/" replace />;

  return (
    <main className="container auth">
      <div className="auth__card">
        <img className="auth__logo" src={logoImg} alt="Gamelens" />
        <Button onClick={login}>Accedi con Google</Button>
      </div>
    </main>
  );
}
