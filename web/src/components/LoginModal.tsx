import { X } from 'lucide-react';
import { useRef } from 'react';
import logoImg from '../assets/logo.png';
import { useAuth } from '../auth';
import { Button } from './ui';
import '../styles/LoginModal.css';

export function LoginModal() {
  const { login } = useAuth();
  const dialog = useRef<HTMLDialogElement>(null);

  return (
    <>
      <button
        type="button"
        className="btn btn--ghost login-trigger"
        onClick={() => dialog.current?.showModal()}
      >
        <strong aria-hidden>G</strong> Continua con Google
      </button>

      <dialog
        ref={dialog}
        className="login-modal"
        aria-label="Accesso a Gamelens"
        onClick={(e) => {
          // clic sullo sfondo scuro
          if (e.target === e.currentTarget) dialog.current?.close();
        }}
      >
        <div className="auth__card">
          <button
            type="button"
            className="icon-btn login-modal__close"
            aria-label="Chiudi"
            onClick={() => dialog.current?.close()}
          >
            <X />
          </button>
          <img className="auth__logo" src={logoImg} alt="Gamelens" />
          <Button onClick={login}>
            <strong aria-hidden className="login-modal__g">
              G
            </strong>{' '}
            Accedi con Google
          </Button>
        </div>
      </dialog>
    </>
  );
}
