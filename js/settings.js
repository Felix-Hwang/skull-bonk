const KEY = 'skullbonk.settings';

// res: render scale relative to the viewport's CSS size (capped by the device pixel ratio).
const QUALITY = {
  low: { fx: 0.3, bloom: false, ambient: false, cover: false, res: 0.75 },
  mid: { fx: 0.6, bloom: false, ambient: true, cover: true, res: 1 },
  high: { fx: 1, bloom: true, ambient: true, cover: true, res: 1.5 },
};

function load() {
  try { return JSON.parse(localStorage.getItem(KEY) || '{}'); } catch { return {}; }
}

const saved = load();
const prefersCalm = () => globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false;

export const settings = {
  shake: saved.shake ?? 1,
  calm: saved.calm ?? prefersCalm(),
  quality: saved.quality ?? null,
  lang: saved.lang ?? null,
  seenTutorial: saved.seenTutorial ?? false,
  music: saved.music ?? 1,
  sfx: saved.sfx ?? 1,
};

export const DEBUG = new URLSearchParams(location.search).has('debug');

export const qualityId = () => settings.quality ?? 'auto';

// Without a pinned choice the device class picks the starting preset and autoquality.js adapts from there.
export const startQuality = isTouch => settings.quality ?? (isTouch ? 'low' : 'high');

export function qualityPreset(isTouch) {
  return QUALITY[startQuality(isTouch)];
}

// Render steps from cheapest to richest; auto quality walks this ladder. `low`, `mid`, `high` sit on 1, 3 and 5.
export const LADDER = [
  { fx: 0.3, bloom: false, res: 0.6 },
  { fx: 0.3, bloom: false, res: 0.75 },
  { fx: 0.6, bloom: false, res: 0.85 },
  { fx: 0.6, bloom: false, res: 1 },
  { fx: 1, bloom: true, res: 1 },
  { fx: 1, bloom: true, res: 1.5 },
];
export const LADDER_AT = { low: 1, mid: 3, high: 5 };

export function saveSettings() {
  try { localStorage.setItem(KEY, JSON.stringify(settings)); } catch { /* private mode: settings last for this visit */ }
}
