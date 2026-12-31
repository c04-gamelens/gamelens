import { trovaProfilo } from './mockProfilo';
import { giocoDemo } from '../demo';
import { ApiError } from './http';
import type { Api, Post, PostDetail, Stats, StatsScope, User } from './types';

export const fakeUser: User = {
  account_id: 1,
  nickname: 'FrameofMind',
  email: 'demo@gamelens.test',
  stato_account: 'ATTIVO',
};

let loggedIn = false;
export const setMockLogin = (value: boolean) => {
  loggedIn = value;
};

// Nello stesso ordine delle card in home: post 1, post 2, post 3...
const descrizioni = [
  'Un Senzaluce attraversa l’Interregno per ricomporre l’Anello Ancestrale, tra castelli in rovina, boss imponenti e un vasto mondo aperto.',
  'Geralt di Rivia, cacciatore di mostri, cerca Ciri in un mondo devastato dalla guerra.',
  'Nell’America del 1899, Arthur Morgan e la banda di Van der Linde sono in fuga mentre l’epoca dei fuorilegge volge al termine.',
  'V cerca di sopravvivere a Night City, una metropoli dominata da corporazioni, bande e impianti cibernetici.',
  'Kratos e suo figlio Atreus viaggiano nei regni della mitologia norrena per spargere le ceneri di Faye.',
  'Nel Giappone dell’era Sengoku, uno shinobi lotta per salvare il suo giovane signore.',
  'Un piccolo cavaliere esplora le profondità di Nidosacro, un antico regno di insetti ormai in rovina.',
  'Zagreus, figlio di Ade, tenta di fuggire dagli Inferi.',
  'Aloy, una cacciatrice, scopre il passato di un mondo in cui la natura è popolata da enormi macchine.',
  'Alla fine dell’Ottocento, un nuovo studente frequenta Hogwarts e scopre un antico segreto che minaccia il mondo magico.',
  'Si lascia la città per far rinascere la fattoria del nonno, tra coltivazioni, animali e nuove amicizie.',
  'Chell torna nei laboratori Aperture e affronta GLaDOS risolvendo enigmi con la pistola portale.',
];

let posts: Post[] = descrizioni.map((_, i) => ({
  post_id: i + 1,
  utente_id: 1,
  videogioco_id: i + 1,
  cattura_id: i + 1,
  descrizione: giocoDemo(i + 1)?.nome ?? `Post ${i + 1}`,
  data_pubblicazione: '2026-12-01T10:00:00Z',
}));

const postHome: Post[] = Array.from({ length: 12 }, (_, i) => ({
  post_id: 201 + i,
  utente_id: 2,
  videogioco_id: 1,
  cattura_id: 201 + i,
  descrizione: `Scatto della community ${i + 1}`,
  data_pubblicazione: '2026-12-03T10:00:00Z',
}));
// Stessi titolo, gioco e immagine della card, così il dettaglio corrisponde
const GIOCHI = [
  'Control',
  'Cyberpunk 2077',
  'Elden Ring',
  'God of War',
  'Hades',
  'Hollow Knight',
  'Red Dead Redemption 2',
  'The Witcher 3',
].map((nome, i) => ({ igdb_id: i + 1, nome }));

// Il dettaglio si ricava dagli stessi dati delle card, così corrisponde
let pubblicato: PostDetail | null = null;

function trovaDettaglio(id: number): PostDetail | null {
  if (pubblicato?.post_id === id) return pubblicato;
  const viewer = loggedIn ? fakeUser : null;
  for (const accountId of [1, 2, 3, 4]) {
    const profilo = trovaProfilo(accountId, viewer, posts);
    const p = [
      ...(profilo?.posts ?? []),
      ...postHome.filter((h) => h.utente_id === accountId),
    ].find((x) => x.post_id === id);
    if (!profilo || !p) continue;
    const demo = giocoDemo(p.post_id);
    const mio = accountId === fakeUser.account_id;
    return {
      post_id: p.post_id,
      titolo: (mio ? demo?.nome : p.descrizione) ?? `Post ${p.post_id}`,
      descrizione: descrizioni[p.post_id - 1] ?? null,
      data_pubblicazione: p.data_pubblicazione,
      cloudinary_url: demo?.src ?? null,
      autore: { account_id: accountId, nickname: profilo.utente.nickname },
      videogioco: {
        videogioco_id: p.videogioco_id,
        nome: demo?.nome ?? 'Gioco di esempio',
      },
    };
  }
  return null;
}

const stats: Record<StatsScope, Stats> = {
  global: { games: 126, shots: 769, badges: 420 },
  me: { games: 32, shots: 123, badges: 43 },
};

async function respond<T>(data: T, empty: T): Promise<T> {
  const state = new URLSearchParams(location.search).get('stato');
  await new Promise((r) => setTimeout(r, state === 'lento' ? 60_000 : 400));
  if (state === 'errore') throw new Error('Errore simulato');
  return state === 'vuoto' ? empty : data;
}

export const mockApi: Api = {
  getPost: async (id) => {
    await respond(null, null); // stessi ritardi ed errori simulati degli altri dati
    const post = trovaDettaglio(id);
    if (!post) throw new ApiError(404);
    return post;
  },
  getMe: () => respond<User | null>(loggedIn ? fakeUser : null, null),
  logout: async () => {
    loggedIn = false;
  },
  getPosts: () => respond(postHome, []),
  getProfile: (id) => {
    const profilo = trovaProfilo(id, loggedIn ? fakeUser : null, posts);
    return respond(profilo, profilo && { ...profilo, posts: [] });
  },
  deletePost: async (id) => {
    await respond(null, null);
    posts = posts.filter((p) => p.post_id !== id);
  },
  getGames: () => respond(GIOCHI, []),
  // Finto: lo scatto si apre nel dettaglio ma non entra nella griglia
  publishPost: async (scatto) => {
    await new Promise((r) => setTimeout(r, 800));
    await respond(null, null);
    pubblicato = {
      post_id: 999,
      titolo: scatto.titolo,
      descrizione: scatto.descrizione || null,
      data_pubblicazione: new Date().toISOString(),
      cloudinary_url: URL.createObjectURL(scatto.immagine),
      autore: { account_id: 1, nickname: fakeUser.nickname },
      videogioco: {
        videogioco_id: scatto.videogioco_id,
        nome:
          GIOCHI.find((g) => g.igdb_id === scatto.videogioco_id)?.nome ?? '',
      },
    };
    return { post_id: 999 };
  },
  getStats: (scope) => respond<Stats | null>(stats[scope], null),
};
