import { Camera, Gamepad2, Heart, Image, Sparkles, Star } from 'lucide-react';
import { useNavigate, useParams } from 'react-router';
import { ModificaProfilo } from '../components/ModificaProfilo';
import { SoloProprietario } from '../components/SoloProprietario';

export function ModificaProfiloPage() {
  const id = Number(useParams().id);
  const navigate = useNavigate();

  return (
    <main className="mp-page">
      <div className="mp-bg-icons" aria-hidden>
        <Camera className="mp-bg-icon mp-bg-icon--1" size={48} />
        <Gamepad2 className="mp-bg-icon mp-bg-icon--2" size={52} />
        <Heart className="mp-bg-icon mp-bg-icon--3" size={38} />
        <Image className="mp-bg-icon mp-bg-icon--4" size={44} />
        <Sparkles className="mp-bg-icon mp-bg-icon--5" size={32} />
        <Star className="mp-bg-icon mp-bg-icon--6" size={34} />
      </div>

      <div className="container mp-page__content">
        <h1>Modifica Profilo e Impostazioni Account</h1>
        <SoloProprietario id={id}>
          {({ utente }) => (
            <ModificaProfilo
              utente={utente}
              onClose={() => navigate(`/utenti/${id}`)}
            />
          )}
        </SoloProprietario>
      </div>
    </main>
  );
}
