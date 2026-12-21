import { useState } from 'react';
import { login, useCurrentUser, useLogout } from '../hooks/useCurrentUser';

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000';

export function AuthTestPage() {
  const { user, isAuthenticated, loading, error } = useCurrentUser();
  const logoutMutation = useLogout();
  const [statusNote, setStatusNote] = useState<string>('');

  function setDevCookie(value: 'ok' | 'banned' | 'deleted') {
    // Funziona se frontend e backend sono sullo stesso host (es. localhost)
    document.cookie = `gamelens_session=${value}; path=/; SameSite=Lax`;
    setStatusNote(
      `Cookie impostato su "${value}" — ricarica o riapri la query.`
    );
    window.location.reload();
  }

  return (
    <div style={{ padding: 24, fontFamily: 'sans-serif', maxWidth: 640 }}>
      <h2>Test Auth Skeleton</h2>

      <div
        style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 16 }}
      >
        <button onClick={() => setDevCookie('ok')}>Simula Loggato</button>
        <button onClick={() => setDevCookie('banned')}>
          Simula Bannato (403)
        </button>
        <button onClick={() => setDevCookie('deleted')}>
          Simula Eliminato (404)
        </button>
        <button onClick={() => login('/')}>Login Google (302)</button>
        <button
          onClick={() => logoutMutation.mutate()}
          disabled={logoutMutation.isPending}
        >
          Logout
        </button>
      </div>

      {statusNote && <p style={{ color: '#555' }}>{statusNote}</p>}

      <pre
        style={{
          background: '#111',
          color: '#eee',
          padding: 16,
          borderRadius: 8,
        }}
      >
        {JSON.stringify(
          {
            apiUrl: API_URL,
            loading,
            isAuthenticated,
            user,
            error: error
              ? { status: error.status, message: error.message }
              : null,
            logoutPending: logoutMutation.isPending,
          },
          null,
          2
        )}
      </pre>
    </div>
  );
}
