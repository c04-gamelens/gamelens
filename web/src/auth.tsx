import { createContext, useContext, type ReactNode } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { api, USE_MOCK, type User } from './api';
import { loginUrl } from './api/http';
import { setMockLogin } from './api/mock';

type Auth = { user: User | null; login: () => void; logout: () => void };
const AuthContext = createContext<Auth | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const qc = useQueryClient();
  const me = useQuery({ queryKey: ['me'], queryFn: api.getMe });
  const refresh = () => qc.invalidateQueries({ queryKey: ['me'] });

  const value: Auth = {
    user: me.data ?? null,
    login: () => {
      if (USE_MOCK) {
        setMockLogin(true);
        void refresh();
      } else window.location.href = loginUrl();
    },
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
  const { user, login, logout } = useAuth();
  if (!USE_MOCK) return null;
  return (
    <label className="dev-switch">
      <input
        type="checkbox"
        checked={!!user}
        onChange={user ? logout : login}
      />{' '}
      Utente loggato
    </label>
  );
}
