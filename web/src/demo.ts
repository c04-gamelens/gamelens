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

export function giocoDemo(n: number) {
  const [id, nome] = giochi[(n - 1) % giochi.length];
  return { nome, src: `${CDN}/${id}/header.jpg` };
}

export const BANNER_IMG = `${CDN}/1245620/library_hero.jpg`;
