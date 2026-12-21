import { Navigate } from 'react-router';
import { useAuth } from '../auth';
import { Button } from '../components/ui';

export function LoginPage() {
  const { user, login } = useAuth();
  if (user) return <Navigate to="/" replace />;
  return (
    <main className="container login">
      <h1>Accedi a GameLens</h1>
      <Button variant="ghost" onClick={login}>
        Accedi con Google
      </Button>
    </main>
  );
}
