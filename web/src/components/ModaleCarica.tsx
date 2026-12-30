import {
  useEffect,
  useId,
  useRef,
  useState,
  type ChangeEvent,
  type DragEvent,
  type FormEvent,
} from 'react';
import { useMutation } from '@tanstack/react-query';
import { api, type Gioco } from '../api';
import { SelettoreGioco } from './SelettoreGioco';
import { Button, TextField } from './ui';
import { ImagePlus, LoaderCircle, UploadCloud, X } from 'lucide-react';
import logoIcon from '../assets/logo-icon.png';

const FORMATI = ['image/png', 'image/jpeg', 'image/webp'];
const MAX_MB = 10;

type Errori = {
  immagine?: string;
  gioco?: string;
  titolo?: string;
  descrizione?: string;
};

type Props = {
  onAnnulla: () => void;
  onPubblicato: (postId: number) => void;
};

export function ModaleCarica({ onAnnulla, onPubblicato }: Props) {
  const id = useId();
  const dialog = useRef<HTMLDialogElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [anteprima, setAnteprima] = useState<string | null>(null);
  const [inDrag, setInDrag] = useState(false);
  const [gioco, setGioco] = useState<Gioco | null>(null);
  const [titolo, setTitolo] = useState('');
  const [descrizione, setDescrizione] = useState('');
  const [errori, setErrori] = useState<Errori>({});

  const invio = useMutation({
    mutationFn: api.publishPost,
    onSuccess: ({ post_id }) => onPubblicato(post_id),
  });

  useEffect(() => {
    dialog.current?.showModal();
  }, []);

  useEffect(
    () => () => {
      if (anteprima) URL.revokeObjectURL(anteprima);
    },
    [anteprima]
  );

  const validaEImpostaFile = (nuovo?: File) => {
    if (!nuovo) return;
    const errore = !FORMATI.includes(nuovo.type)
      ? 'Formato non valido: usa PNG, JPG o WEBP.'
      : nuovo.size > MAX_MB * 1024 * 1024
        ? `L'immagine supera ${MAX_MB} MB.`
        : undefined;
    setErrori((x) => ({ ...x, immagine: errore }));
    if (errore) return;
    setFile(nuovo);
    setAnteprima(URL.createObjectURL(nuovo));
  };

  const scegliFile = (e: ChangeEvent<HTMLInputElement>) => {
    validaEImpostaFile(e.target.files?.[0]);
  };

  const gestisciDrop = (e: DragEvent<HTMLLabelElement>) => {
    e.preventDefault();
    setInDrag(false);
    validaEImpostaFile(e.dataTransfer.files?.[0]);
  };

  const pubblica = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const nuovi: Errori = {
      immagine: file ? undefined : "Seleziona un'immagine.",
      gioco: gioco ? undefined : "Seleziona un videogioco dall'elenco.",
      titolo: titolo.trim() ? undefined : 'Inserisci un titolo.',
      descrizione: descrizione.trim()
        ? undefined
        : 'Inserisci una descrizione.',
    };
    setErrori(nuovi);
    if (!file || !gioco || !titolo.trim() || !descrizione.trim()) return;
    invio.mutate({
      immagine: file,
      videogioco_id: gioco.igdb_id,
      titolo: titolo.trim(),
      descrizione: descrizione.trim(),
    });
  };

  return (
    <dialog
      ref={dialog}
      className="popup carica"
      aria-labelledby={`${id}-h`}
      onCancel={(e) => {
        e.preventDefault();
        if (e.target === dialog.current && !invio.isPending) onAnnulla();
      }}
      onClick={(e) => {
        if (e.target === dialog.current && !invio.isPending) onAnnulla();
      }}
    >
      <div className="carica__accent" aria-hidden />

      <div className="carica__inner">
        <div className="carica__testa">
          <div className="carica__titolo-wrap">
            <span className="carica__badge-icona" aria-hidden>
              <img src={logoIcon} alt="" className="carica__badge-logo" />
            </span>
            <div>
              <h2 id={`${id}-h`}>Carica uno scatto</h2>
              <p className="carica__sottotitolo">
                Condividi un nuovo scatto con la community
              </p>
            </div>
          </div>

          <button
            type="button"
            className="icon-btn carica__chiudi"
            aria-label="Chiudi"
            disabled={invio.isPending}
            onClick={onAnnulla}
          >
            <X size={20} aria-hidden />
          </button>
        </div>

        <form className="carica__modulo" onSubmit={pubblica} noValidate>
          <div className="gl-field">
            <label
              className={`carica__area ${anteprima ? 'carica__area--piena' : ''} ${
                inDrag ? 'carica__area--drag' : ''
              } ${errori.immagine ? 'carica__area--errore' : ''}`}
              onDragOver={(e) => {
                e.preventDefault();
                setInDrag(true);
              }}
              onDragLeave={() => setInDrag(false)}
              onDrop={gestisciDrop}
            >
              {anteprima ? (
                <>
                  <img src={anteprima} alt="Anteprima dello scatto" />
                  <div className="carica__overlay">
                    <ImagePlus size={24} aria-hidden />
                    <span>Cambia immagine</span>
                  </div>
                </>
              ) : (
                <span className="carica__vuoto">
                  <span className="carica__cerchio-icona" aria-hidden>
                    <UploadCloud size={30} />
                  </span>
                  <strong>Trascina qui il tuo scatto</strong>
                  <span className="carica__vuoto-sub">
                    oppure clicca per sfogliare
                  </span>
                  <small className="carica__hint">
                    PNG, JPG o WEBP, max {MAX_MB} MB
                  </small>
                </span>
              )}
              <input
                type="file"
                className="carica__file"
                accept={FORMATI.join(',')}
                aria-label={
                  anteprima ? 'Cambia immagine' : 'Seleziona immagine'
                }
                aria-invalid={!!errori.immagine}
                onChange={scegliFile}
              />
            </label>
            {errori.immagine && (
              <span className="gl-error" role="alert">
                {errori.immagine}
              </span>
            )}
          </div>

          <div className="carica__campi">
            <SelettoreGioco
              valore={gioco}
              errore={errori.gioco}
              onChange={(g) => {
                setGioco(g);
                setErrori((x) => ({ ...x, gioco: undefined }));
              }}
            />

            <TextField
              label="Titolo"
              placeholder="Inserisci un titolo..."
              value={titolo}
              maxLength={100}
              error={errori.titolo}
              onChange={(e) => {
                setTitolo(e.target.value);
                setErrori((x) => ({ ...x, titolo: undefined }));
              }}
            />

            <div className="gl-field">
              <div className="carica__label-row">
                <label htmlFor={`${id}-d`}>Descrizione</label>
                <span className="carica__contatore">
                  {descrizione.length}/250
                </span>
              </div>
              <textarea
                id={`${id}-d`}
                className="gl-input mp-textarea"
                rows={4}
                maxLength={250}
                placeholder="Descrivi il tuo scatto..."
                aria-invalid={!!errori.descrizione}
                aria-describedby={
                  errori.descrizione ? `${id}-d-err` : undefined
                }
                value={descrizione}
                onChange={(e) => {
                  setDescrizione(e.target.value);
                  setErrori((x) => ({ ...x, descrizione: undefined }));
                }}
              />
              {errori.descrizione && (
                <span id={`${id}-d-err`} className="gl-error" role="alert">
                  {errori.descrizione}
                </span>
              )}
            </div>

            {invio.isError && (
              <p className="gl-error" role="alert">
                Pubblicazione non riuscita. Riprova.
              </p>
            )}

            <div className="popup__actions carica__actions">
              <Button
                variant="outline"
                onClick={onAnnulla}
                disabled={invio.isPending}
              >
                Annulla
              </Button>
              <Button type="submit" disabled={invio.isPending}>
                {invio.isPending && (
                  <LoaderCircle size={16} className="gira" aria-hidden />
                )}
                Pubblica
              </Button>
            </div>
          </div>
        </form>
      </div>
    </dialog>
  );
}
