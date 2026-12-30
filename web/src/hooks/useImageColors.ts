import { useEffect, useState } from 'react';

type Hues = [number, number];

// Trova le due tonalità più presenti, ignorando grigi e pixel molto scuri
function dominantHues(img: HTMLImageElement): Hues | null {
  const size = 48;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (!ctx) return null;

  ctx.drawImage(img, 0, 0, size, size);
  const { data } = ctx.getImageData(0, 0, size, size);
  const bins = Array.from({ length: 12 }, () => ({ weight: 0, sum: 0 }));

  for (let i = 0; i < data.length; i += 4) {
    const r = data[i] / 255;
    const g = data[i + 1] / 255;
    const b = data[i + 2] / 255;
    const max = Math.max(r, g, b);
    const delta = max - Math.min(r, g, b);
    if (delta < 0.15 || max < 0.2) continue;

    let h =
      max === r
        ? ((g - b) / delta + 6) % 6
        : max === g
          ? (b - r) / delta + 2
          : (r - g) / delta + 4;
    h *= 60;

    const bin = bins[Math.floor(h / 30) % 12];
    bin.weight += delta;
    bin.sum += h * delta;
  }

  const [first, second] = bins
    .filter((bin) => bin.weight > 0)
    .sort((a, b) => b.weight - a.weight);
  if (!first) return null;

  const main = Math.round(first.sum / first.weight);
  return [main, second ? Math.round(second.sum / second.weight) : main];
}

export function useImageColors(src: string | null): Hues | null {
  const [result, setResult] = useState<{ src: string; hues: Hues | null }>();

  useEffect(() => {
    if (!src) return;
    let active = true;
    const img = new Image();
    img.crossOrigin = 'anonymous';
    img.onload = () => {
      if (!active) return;
      try {
        setResult({ src, hues: dominantHues(img) });
      } catch {
        setResult({ src, hues: null }); // CORS non consentito
      }
    };
    img.src = src;
    return () => {
      active = false;
    };
  }, [src]);

  return result && result.src === src ? result.hues : null;
}
