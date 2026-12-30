// [base, bagliore in basso, riflesso in alto]
export type Palette = [string, string, string];

const palettes: [string, Palette][] = [
  ['cyberpunk', ['#8a7a00', '#d1007a', '#007f99']],
  ['red dead', ['#8c1c12', '#d35400', '#a93a1a']],
  ['grand theft', ['#343aa8', '#d9776a', '#6a3d9a']],
  ['elden', ['#4a3a12', '#b8860b', '#6b5a24']],
  ['witcher', ['#3b0d0d', '#a31515', '#4a4a52']],
  ['god of war', ['#17324d', '#a8321f', '#3f6f8f']],
  ['sekiro', ['#5c1010', '#d9601a', '#2b2b2b']],
  ['hollow', ['#141c3a', '#3f7fa6', '#3a2f66']],
  ['hades', ['#5a0a14', '#e8561e', '#6d1b5c']],
  ['horizon', ['#0f4c5c', '#d9731a', '#2a7f7a']],
  ['hogwarts', ['#1b1f4b', '#9a6b1f', '#4b2a63']],
  ['stardew', ['#2f6b2a', '#c98a1b', '#2b6f9e']],
  ['portal', ['#0b4f8a', '#e07b00', '#3a5566']],
];

export function gameColors(nome: string): Palette | null {
  const n = nome.toLowerCase();
  return palettes.find(([chiave]) => n.includes(chiave))?.[1] ?? null;
}
