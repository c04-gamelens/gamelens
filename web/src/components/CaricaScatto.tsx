import { createContext, useContext, useState, type ReactNode } from 'react';
import { useNavigate } from 'react-router';
import { useAuth } from '../auth';
import { ModaleCarica } from './ModaleCarica';

const CaricaContext = createContext<(() => void) | null>(null);

export function CaricaProvider({ children }: { children: ReactNode }) {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [aperto, setAperto] = useState(false);
  const [conferma, setConferma] = useState(false);

  const apri = () => {
    if (!user) return void navigate('/accedi');
    setConferma(false);
    setAperto(true);
  };

  // Smontando il modale il modulo si svuota
  const annulla = () => {
    setAperto(false);
    navigate('/');
  };

  const pubblicato = (postId: number) => {
    setAperto(false);
    setConferma(true);
    setTimeout(() => setConferma(false), 4000);
    navigate(`/post/${postId}`);
  };

  return (
    <CaricaContext.Provider value={apri}>
      {children}
      {aperto && user && (
        <ModaleCarica onAnnulla={annulla} onPubblicato={pubblicato} />
      )}
      {conferma && (
        <p className="avviso" role="status">
          Scatto pubblicato!
        </p>
      )}
    </CaricaContext.Provider>
  );
}

// eslint-disable-next-line react-refresh/only-export-components
export function useCarica() {
  const apri = useContext(CaricaContext);
  if (!apri) throw new Error('useCarica richiede CaricaProvider');
  return apri;
}
