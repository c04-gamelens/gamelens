import { createContext, useContext, useEffect, type ReactNode } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api, USE_MOCK, type User } from './api';
import { loginUrl } from './api/http';
import { setMockLogin } from './api/mock';

type Auth = { user: User | null; login: () => void; logout: () => void };
const AuthContext = createContext<Auth | null>(null);

const POPUP = 'gamelens-google-login';

export function AuthProvider({ children }: { children: ReactNode }) {
  const qc = useQueryClient();
  const me = useQuery({ queryKey: ['me'], queryFn: api.getMe });
  const refresh = () => qc.invalidateQueries({ queryKey: ['me'] });

  // Se questa è la finestra popup e il login è riuscito, si chiude da sola
  useEffect(() => {
    if (window.name === POPUP && me.data) window.close();
  }, [me.data]);

  const login = () => {
    if (USE_MOCK) {
      setMockLogin(true); // accesso finto finché non c'è il backend
      void refresh();
      return;
    }

    const left = window.screenX + (window.outerWidth - 500) / 2;
    const top = window.screenY + (window.outerHeight - 650) / 2;
    const popup = window.open(
      loginUrl(),
      POPUP,
      `popup,width=500,height=650,left=${left},top=${top}`
    );

    if (!popup) {
      window.location.href = loginUrl(); // popup bloccato: redirect normale
      return;
    }
    // Controlla ogni secondo finché il popup resta aperto
    const timer = window.setInterval(() => {
      void refresh();
      if (popup.closed) window.clearInterval(timer);
    }, 1000);
  };

  const value: Auth = {
    user: me.data ?? null,
    login,
    logout: () => {
      api.logout().finally(refresh);
    },
  };
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  const auth = useContext(AuthContext);
  if (!auth) throw new Error('useAuth richiede AuthProvider');
  return auth;
}

export function DevAuthSwitch() {
  const { user, logout } = useAuth();
  const qc = useQueryClient();
  if (!USE_MOCK) return null;
  const accedi = () => {
    setMockLogin(true);
    void qc.invalidateQueries({ queryKey: ['me'] });
  };
  return (
    <label className="dev-switch">
      <input
        type="checkbox"
        checked={!!user}
        onChange={user ? logout : accedi}
      />{' '}
      Utente loggato
    </label>
  );
}
