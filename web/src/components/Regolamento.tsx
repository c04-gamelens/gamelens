import {
  Award,
  Camera,
  EyeOff,
  ShieldAlert,
  Trophy,
  type LucideIcon,
} from 'lucide-react';
import {
  useCallback,
  useEffect,
  useId,
  useRef,
  useState,
  type ReactNode,
} from 'react';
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
    titolo: 'Risparmia la prima run altrui',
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

function GemmaDorata({ idSuffix }: { idSuffix: string }) {
  const gradId = `gold-gem-${idSuffix}`;
  const facetId = `gold-facet-${idSuffix}`;

  return (
    <svg
      viewBox="0 0 36 44"
      width="32"
      height="40"
      className="gold-gem__svg"
      aria-hidden
    >
      <defs>
        <linearGradient id={gradId} x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#fff394" />
          <stop offset="45%" stopColor="#ffd000" />
          <stop offset="100%" stopColor="#b87300" />
        </linearGradient>
        <linearGradient id={facetId} x1="0%" y1="100%" x2="100%" y2="0%">
          <stop offset="0%" stopColor="#9c5a00" />
          <stop offset="100%" stopColor="#fff7b8" />
        </linearGradient>
      </defs>
      <polygon
        points="18,2 33,13 27,42 9,42 3,13"
        fill={`url(#${gradId})`}
        stroke="#fff6b3"
        strokeWidth="1.5"
      />
      <polygon
        points="18,7 27,15 23,36 13,36 9,15"
        fill={`url(#${facetId})`}
        opacity="0.75"
      />
      <line
        x1="3"
        y1="13"
        x2="33"
        y2="13"
        stroke="#fff8cc"
        strokeWidth="1"
        opacity="0.7"
      />
    </svg>
  );
}

export function RegolamentoButton({
  className = 'link-upper',
  children,
}: {
  className?: string;
  children: ReactNode;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const scroller = useRef<HTMLDivElement>(null);
  const track = useRef<HTMLDivElement>(null);
  const dragging = useRef(false);
  const titleId = useId();
  const gemId = useId().replace(/:/g, '');

  const [scrollRatio, setScrollRatio] = useState(0);
  const [hasOverflow, setHasOverflow] = useState(false);

  const syncScroll = useCallback(() => {
    const el = scroller.current;
    if (!el) return;
    const max = el.scrollHeight - el.clientHeight;
    setHasOverflow(max > 4);
    setScrollRatio(max > 0 ? el.scrollTop / max : 0);
  }, []);

  useEffect(() => {
    const dlg = dialog.current;
    const el = scroller.current;
    if (!dlg || !el) return;

    const handleToggle = () => {
      if (dlg.open) {
        requestAnimationFrame(syncScroll);
      }
    };

    const observer = new ResizeObserver(syncScroll);
    observer.observe(el);
    dlg.addEventListener('toggle', handleToggle);
    window.addEventListener('resize', syncScroll);

    return () => {
      observer.disconnect();
      dlg.removeEventListener('toggle', handleToggle);
      window.removeEventListener('resize', syncScroll);
    };
  }, [syncScroll]);

  const scrollToClientY = useCallback((clientY: number) => {
    const el = scroller.current;
    const tr = track.current;
    if (!el || !tr) return;
    const rect = tr.getBoundingClientRect();
    const gemHalf = 20;
    const usable = Math.max(1, rect.height - gemHalf * 2);
    const clamped = Math.min(Math.max(clientY - rect.top - gemHalf, 0), usable);
    const ratio = clamped / usable;
    const max = el.scrollHeight - el.clientHeight;
    el.scrollTop = ratio * max;
  }, []);

  useEffect(() => {
    const onMove = (e: PointerEvent) => {
      if (!dragging.current) return;
      scrollToClientY(e.clientY);
    };
    const onUp = () => {
      dragging.current = false;
    };
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);
    return () => {
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
    };
  }, [scrollToClientY]);

  return (
    <>
      <button
        type="button"
        className={className}
        onClick={() => {
          dialog.current?.showModal();
          requestAnimationFrame(syncScroll);
        }}
      >
        {children}
      </button>

      <dialog
        ref={dialog}
        className="rules"
        aria-label="Linee guida della community"
        onClick={(e) => {
          if (e.target === e.currentTarget) e.currentTarget.close();
        }}
      >
        <div className="rules__shell">
          <div ref={scroller} className="rules__scroll" onScroll={syncScroll}>
            <div className="rules__body">
              {/* Parte dall'inizio con la scritta gialla stile LED */}
              <p id={titleId} className="rules__led-title">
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

              {/* Altre regole con icone molto grandi senza riquadro e achievement sempre da capo */}
              <ol className="rules__points">
                {lineeGuida.map(
                  ({ achievement, titolo, descrizione, Icona }) => (
                    <li key={titolo} className="achievement-item">
                      <Icona
                        className="achievement-item__icon"
                        size={80}
                        strokeWidth={1.65}
                        aria-hidden
                      />
                      <div className="achievement-item__body">
                        <strong>{titolo}</strong>
                        <div className="achievement-item__badge-row">
                          <span className="neon-badge">
                            <Trophy size={16} aria-hidden />
                            <span>Achievement · {achievement}</span>
                          </span>
                        </div>
                        <p>{descrizione}</p>
                      </div>
                    </li>
                  )
                )}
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
          </div>

          {hasOverflow && (
            <div
              ref={track}
              className="gem-rail"
              aria-hidden
              onPointerDown={(e) => {
                dragging.current = true;
                scrollToClientY(e.clientY);
              }}
            >
              <div className="gem-rail__line" />
              <div
                className="gem-rail__gem"
                style={{
                  top: `calc(20px + ${scrollRatio} * (100% - 40px))`,
                }}
              >
                <GemmaDorata idSuffix={gemId} />
              </div>
            </div>
          )}
        </div>
      </dialog>
    </>
  );
}
