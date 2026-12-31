import { useId } from 'react';
import type { ProfiloPubblico } from '../api';
import { Avatar } from './Avatar';
import { Button, TextField } from './ui';
import { Pencil } from 'lucide-react';

type Props = { utente: ProfiloPubblico; onClose: () => void };

// Scheletro: il salvataggio arriverà con GL-RF-GAP-04 / GL-SC-01
export function ModificaProfilo({ utente, onClose }: Props) {
  const bioId = useId();
  const fileId = useId();

  return (
    <div className="mp-card">
      <div className="mp-card__accent" aria-hidden />

      <form
        className="mp-card__body"
        aria-label="Modifica profilo"
        onSubmit={(e) => e.preventDefault()}
      >
        <h2 className="mp-card__title">Informazioni Profilo</h2>

        <div className="mp-grid">
          <div className="mp-avatar-col">
            <label
              htmlFor={fileId}
              className="mp-avatar-upload"
              aria-label="Modifica immagine del profilo"
            >
              <Avatar name={utente.nickname} src={utente.avatar} />
              <span className="mp-avatar-upload__overlay" aria-hidden>
                <Pencil size={24} />
              </span>
            </label>
            <input
              id={fileId}
              className="mp-file-input"
              type="file"
              accept="image/png,image/jpeg,image/webp"
            />
          </div>

          <div className="mp-fields-col">
            <TextField
              label="Nickname"
              defaultValue={utente.nickname}
              maxLength={30}
              autoFocus
            />
            <div className="gl-field">
              <label htmlFor={bioId}>Biografia</label>
              <textarea
                id={bioId}
                className="gl-input mp-textarea"
                rows={4}
                defaultValue={utente.biografia ?? ''}
              />
            </div>

            <div className="mp-actions">
              <Button type="button" variant="outline" onClick={onClose}>
                Annulla
              </Button>
              <Button type="submit">Salva modifiche</Button>
            </div>
          </div>
        </div>
      </form>

      <section className="mp-danger" aria-label="Zona Pericolosa">
        <div>
          <h3>Zona Pericolosa</h3>
          <p>
            L’eliminazione dell’account è irreversibile e rimuoverà tutti i tuoi
            dati in conformità al GDPR
          </p>
        </div>
        <button type="button" className="gl-btn mp-danger__btn">
          Elimina Account
        </button>
      </section>
    </div>
  );
}
