import { createContext, useContext, useState, type ReactNode } from 'react';
import { fakeUser } from './api/mock';
import type { User } from './api';

type Auth = { user: User | null; login: () => void; logout: () => void };
const AuthContext = createContext<Auth | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const value = {
    user,
    login: () => setUser(fakeUser),
    logout: () => setUser(null),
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
  if (!import.meta.env.DEV) return null;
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
