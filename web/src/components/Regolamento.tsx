import { X } from 'lucide-react';
import { useId, useRef, type ReactNode } from 'react';
import '../styles/Regolamento.css';

const punti = [
  ['Rispetta gli altri', 'Niente insulti o attacchi personali.'],
  [
    'Pubblica scatti di gioco',
    'Gamelens è dedicata alle catture dei videogiochi.',
  ],
  ['Niente contenuti offensivi o spam', 'Verranno rimossi.'],
  ['Usa bene i badge', 'Servono a premiare gli scatti che ti piacciono.'],
];

const sezioni = [
  {
    titolo: 'Comportamento',
    testo: [
      'Rispetta gli utenti e il loro lavoro. Non usare badge e segnalazioni in modo scorretto.',
    ],
  },
  {
    titolo: 'Cosa puoi pubblicare',
    testo: [
      'Puoi pubblicare catture fatte nei videogiochi.',
      'Non puoi pubblicare contenuti offensivi, spam o immagini che non riguardano i videogiochi.',
    ],
  },
  {
    titolo: 'Segnalazioni',
    testo: [
      'Se un post viola le regole, puoi premere “Segnala” e scegliere il motivo. Devi aver effettuato l’accesso.',
    ],
  },
  {
    titolo: 'Shadow ban',
    testo: [
      'Un post con molte segnalazioni viene nascosto dal feed. L’autore riceve un’email.',
      'Un amministratore controlla il post. Se è tutto in regola, il post torna visibile e le segnalazioni vengono azzerate.',
    ],
  },
  {
    titolo: 'Ban',
    testo: [
      'Se il post viola le regole, l’amministratore lo elimina e applica un ban temporaneo o permanente. Ricevi un’email con il motivo.',
      'Durante il ban non puoi accedere né pubblicare. Con il ban permanente vengono eliminati il profilo e tutti i post.',
    ],
  },
];

export function RegolamentoButton({
  className = 'link-upper',
  children,
}: {
  className?: string;
  children: ReactNode;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const titleId = useId();

  return (
    <>
      <button
        type="button"
        className={className}
        onClick={() => dialog.current?.showModal()}
      >
        {children}
      </button>

      <dialog
        ref={dialog}
        className="rules"
        aria-labelledby={titleId}
        onClick={(e) => {
          if (e.target === e.currentTarget) e.currentTarget.close();
        }}
      >
        <div className="rules__body">
          <header className="rules__head">
            <h2 id={titleId}>Linee guida della community</h2>
            <button
              type="button"
              className="icon-btn"
              aria-label="Chiudi"
              onClick={() => dialog.current?.close()}
            >
              <X size={24} />
            </button>
          </header>

          <ol className="rules__points">
            {punti.map(([titolo, testo]) => (
              <li key={titolo}>
                <strong>{titolo}</strong>
                <span>{testo}</span>
              </li>
            ))}
          </ol>

          <div className="rules__text">
            <h3>Regolamento</h3>
            {sezioni.map((s) => (
              <section key={s.titolo}>
                <h4>{s.titolo}</h4>
                {s.testo.map((t) => (
                  <p key={t}>{t}</p>
                ))}
              </section>
            ))}
          </div>

          <aside className="rules__disclaimer">
            <h3>Disclaimer</h3>
            <p>
              Marchi, loghi e catture dei videogiochi appartengono ai rispettivi
              publisher e sviluppatori. I diritti sul sito e sul client
              appartengono a Gamelens.
            </p>
          </aside>
        </div>
      </dialog>
    </>
  );
}
