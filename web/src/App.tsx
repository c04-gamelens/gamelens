import { useState } from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthTestPage } from './pages/AuthTestPage';
import RandomGames from './pages/RandomGames';

const queryClient = new QueryClient();

export default function App() {
  const [view, setView] = useState<'games' | 'auth'>('auth');

  return (
    <QueryClientProvider client={queryClient}>
      <div style={{ display: 'flex', gap: 8, padding: 8 }}>
        <button onClick={() => setView('games')}>RandomGames</button>
        <button onClick={() => setView('auth')}>AuthTestPage</button>
      </div>
      {view === 'games' ? <RandomGames /> : <AuthTestPage />}
    </QueryClientProvider>
  );
}
