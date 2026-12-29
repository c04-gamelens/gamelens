import {
  Award,
  Camera,
  EyeOff,
  ShieldAlert,
  Trophy,
  X,
  type LucideIcon,
} from 'lucide-react';
import { useId, useRef, type ReactNode } from 'react';
import '../styles/Regolamento.css';

interface LineaGuida {
  achievement: string;
  titolo: string;
  descrizione: string;
  Icona: LucideIcon;
}

const regolePrincipali: string[] = [
  'Sii gentile e rispetta la community',
  'Niente spoiler e tagga il gioco giusto',
  'Premia i bei scatti con i badge',
];

const lineeGuida: LineaGuida[] = [
  {
    achievement: 'CLEAN FRAME',
    titolo: 'Scatta capolavori, non il menu di pausa',
    descrizione:
      'Se puoi, nascondi HUD, barre e notifiche e resta entro PNG, JPEG o WEBP (max 20 MB), taggando il gioco giusto.',
    Icona: Camera,
  },
  {
    achievement: 'ZERO SPOILER',
    titolo: 'Rispetta la prima run altrui',
    descrizione:
      'Niente colpi di scena o boss segreti spiattellati senza avviso appena esce un gioco: salva la sorpresa a chi è ancora in game.',
    Icona: EyeOff,
  },
  {
    achievement: 'CRITICO D’ARTE',
    titolo: 'Usa i badge, non il veleno',
    descrizione:
      'Premia composizioni e luci con i badge tematici. Se uno scatto non ti fa impazzire, scorri oltre: lo Spazio Comune è grande.',
    Icona: Award,
  },
  {
    achievement: 'NO BOSS TOSSICO',
    titolo: 'Zero tossicità e niente furti',
    descrizione:
      'Niente insulti, contenuti offensivi o scatti spacciati per tuoi. Qui si condivide la passione, non si fa a gara a chi spara più forte.',
    Icona: ShieldAlert,
  },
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
              <X size={28} />
            </button>
          </header>

          {/* Scritta iniziale grande in giallo stile LED */}
          <p className="rules__led-title">
            PRESS START · SCATTA CON STILE · ZERO TOSSICITÀ
          </p>

          {/* Le 3 regole principali al centro in giallo, con numero 1, 2, 3 al lato */}
          <ol className="rules__core" aria-label="Tre regole principali">
            {regolePrincipali.map((regola, index) => (
              <li key={regola} className="rules__core-row">
                <span className="rules__core-num">{index + 1}</span>
                <span className="rules__core-text">{regola}</span>
              </li>
            ))}
          </ol>

          {/* Altre regole con icone grandi senza riquadro e achievement sempre da capo */}
          <ol className="rules__points">
            {lineeGuida.map(({ achievement, titolo, descrizione, Icona }) => (
              <li key={titolo} className="achievement-item">
                <Icona
                  className="achievement-item__icon"
                  size={62}
                  strokeWidth={1.75}
                  aria-hidden
                />
                <div className="achievement-item__body">
                  <strong>{titolo}</strong>
                  <div className="achievement-item__badge-row">
                    <span className="neon-badge">
                      <Trophy size={15} aria-hidden />
                      <span>Achievement · {achievement}</span>
                    </span>
                  </div>
                  <p>{descrizione}</p>
                </div>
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
