import { useState } from 'react';
import type { User } from './api';
import { Navbar } from './components/navbar';
import { Footer } from './components/footer';
import { HomePage } from './pages/HomePage';

export default function App() {
  const [user, setUser] = useState<User | null>(null);
  const fakeLogin = () => setUser({ name: 'Utente demo' });

  return (
    <>
      <Navbar
        user={user}
        onLogin={fakeLogin}
        onRegister={fakeLogin}
        onLogout={() => setUser(null)}
      />
      <HomePage isVisitor={!user} onRegister={fakeLogin} />
      <Footer />
    </>
  );
}
