// Immagini fisse per la demo (CDN di Steam): da sostituire con gli scatti veri.
const CDN = 'https://cdn.cloudflare.steamstatic.com/steam/apps';

const giochi = [
  [1245620, 'Elden Ring'],
  [292030, 'The Witcher 3'],
  [1174180, 'Red Dead Redemption 2'],
  [1091500, 'Cyberpunk 2077'],
  [1593500, 'God of War'],
  [814380, 'Sekiro'],
  [367520, 'Hollow Knight'],
  [1145360, 'Hades'],
  [1151640, 'Horizon Zero Dawn'],
  [990080, 'Hogwarts Legacy'],
  [413150, 'Stardew Valley'],
  [620, 'Portal 2'],
] as const;

const file = import.meta.glob<string>('./assets/demo/*/*.{png,jpg,jpeg,webp}', {
  eager: true,
  import: 'default',
});
type Area = 'home' | 'profilo';

const isBanner = (percorso: string) => /\/banner\.\w+$/.test(percorso);
const percorsi = (area: Area) =>
  Object.keys(file)
    .filter((p) => p.startsWith(`./assets/demo/${area}/`))
    .sort();
const scatti = (area: Area) =>
  percorsi(area)
    .filter((p) => !isBanner(p))
    .map((p) => file[p]);
const banner = (area: Area, riserva: number) =>
  file[percorsi(area).find(isBanner) ?? ''] ??
  `${CDN}/${riserva}/library_hero.jpg`;

export function giocoDemo(postId: number) {
  const area: Area = postId <= 100 ? 'profilo' : 'home';
  const meta = giochi.length / 2;
  const inizio = area === 'home' ? 0 : meta;
  const [id, nome] = giochi[inizio + ((postId - 1) % meta)];
  const tue = scatti(area);
  const src = tue.length
    ? tue[(postId - 1) % tue.length]
    : `${CDN}/${id}/header.jpg`;
  return { nome, src };
}

export const BANNER_IMG = banner('home', 1245620);
export const BANNER_PROFILO = banner('profilo', 1174180);
