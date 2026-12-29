import type { Post, Profilo, User } from './types';

type Autore = Omit<User, 'email'>;

const altri: Autore[] = [
  {
    account_id: 2,
    nickname: 'PixelNomad',
    biografia: 'Giro per i mondi aperti in cerca della luce giusta.',
    stato_account: 'ATTIVO',
  },
  { account_id: 3, nickname: 'NuovoArrivato', stato_account: 'ATTIVO' },
  { account_id: 4, nickname: 'Ombra', stato_account: 'SHADOW_BAN' },
];

const postAltri: Post[] = [2, 2, 2, 4, 4].map((utente_id, i) => ({
  post_id: 101 + i,
  utente_id,
  videogioco_id: 1,
  cattura_id: 101 + i,
  descrizione: `Scatto di prova ${101 + i}`,
  data_pubblicazione: '2026-12-02T10:00:00Z',
}));

/** Simula ciò che dovrà fare il backend, filtro shadow ban compreso. */
export function trovaProfilo(
  id: number,
  viewer: User | null,
  postUtente: Post[]
): Profilo | null {
  const me: Autore = {
    account_id: 1,
    nickname: viewer?.nickname ?? 'FrameofMind',
    biografia: 'Colleziono tramonti virtuali.',
    stato_account: 'ATTIVO',
  };
  const autore = [me, ...altri].find((u) => u.account_id === id);
  if (!autore) return null;

  const nascosti =
    autore.stato_account === 'SHADOW_BAN' && viewer?.account_id !== id;
  const { account_id, nickname, biografia, avatar } = autore;

  return {
    utente: { account_id, nickname, biografia, avatar },
    posts: nascosti
      ? []
      : [...postUtente, ...postAltri].filter((p) => p.utente_id === id),
  };
}
