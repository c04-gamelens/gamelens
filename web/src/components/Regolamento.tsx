import { X } from 'lucide-react';
import { useId, useRef, type ReactNode } from 'react';
import '../styles/Regolamento.css';

const punti = [
  [
    'Rispetto reciproco',
    'Evita comportamenti scorretti e incoraggia la community.',
  ],
  ['Solo in-game photography', 'Condividi solo scatti artistici di gioco.'],
  ['Contenuti appropriati', 'Non caricare materiale offensivo o spam.'],
  ['Interazione sana', 'Usa i badge per valorizzare il merito artistico.'],
];

const sezioni = [
  {
    titolo: 'Comportamento nella community',
    testo: [
      'Rispetta gli altri utenti e il loro lavoro. Usa i badge e le segnalazioni in modo corretto.',
    ],
  },
  {
    titolo: 'Contenuti consentiti e vietati',
    testo: [
      'Sono consentite le catture realizzate nei videogiochi.',
      'Sono vietati i contenuti offensivi, lo spam e le immagini non pertinenti.',
    ],
  },
  {
    titolo: 'Segnalazioni',
    testo: [
      'Se un post non rispetta queste linee guida, un utente registrato può premere “Segnala” e scegliere la motivazione.',
    ],
  },
  {
    titolo: 'Shadow ban',
    testo: [
      'Un post che riceve un numero elevato di segnalazioni viene tolto dal feed e non è più visibile agli altri utenti.',
      'L’autore riceve un’email e un amministratore controlla il post. Se lo approva, il post torna visibile e le segnalazioni vengono azzerate.',
    ],
  },
  {
    titolo: 'Ban',
    testo: [
      'Se la violazione è confermata, l’amministratore elimina il post e applica un ban temporaneo o permanente. L’utente riceve un’email con la motivazione.',
      'Il ban blocca l’accesso e il caricamento di nuovi post. Con il ban permanente vengono eliminati il profilo e tutti i post.',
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
              <X size={26} />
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
              I marchi, i loghi e le catture dei videogiochi appartengono ai
              rispettivi publisher e sviluppatori. A Gamelens appartengono i
              diritti sul sito e sul client.
            </p>
          </aside>
        </div>
      </dialog>
    </>
  );
}
