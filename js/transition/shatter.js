import { move, OUT, piece } from './anim.js';
import { mark } from './mark.js';

const TONES = {
  lose: { colors: ['var(--coral-dk)', '#8E2C55', 'var(--ink)'], icon: 'skull' },
  win: { colors: ['var(--gold)', 'var(--gold-dk)', 'var(--gold-hi)'], icon: 'crown' },
  abandon: { colors: ['var(--indigo)', 'var(--indigo-dk)', 'var(--ink-lt)'], icon: 'back' },
};
const HALVES = [
  { clipPath: 'polygon(0 0, 100% 0, 0 100%)', transformOrigin: '33% 33%' },
  { clipPath: 'polygon(100% 0, 100% 100%, 0 100%)', transformOrigin: '67% 67%' },
];
const SPREAD_MS = 220, JITTER_MS = 90;
const GONE = { transform: 'scale(0) rotate(35deg)', opacity: 0 };
const FULL = { transform: 'scale(1.06) rotate(0deg)', opacity: 1 };

function tiles(layer, colors) {
  const size = Math.max(90, Math.min(innerWidth, innerHeight) / 5);
  const cols = Math.ceil(innerWidth / size), rows = Math.ceil(innerHeight / size);
  const w = innerWidth / cols, h = innerHeight / rows, far = Math.hypot(innerWidth, innerHeight) / 2;
  const out = [];
  for (let y = 0; y < rows; y++) {
    for (let x = 0; x < cols; x++) {
      const delay = Math.hypot((x + 0.5) * w - innerWidth / 2, (y + 0.5) * h - innerHeight / 2) / far * SPREAD_MS;
      HALVES.forEach((half, i) => {
        const el = piece(layer, '', { left: `${x * w}px`, top: `${y * h}px`, width: `${w}px`, height: `${h}px`, background: `url(img/ui/facets.webp) center / cover, ${colors[(x + y * 2 + i) % colors.length]}`, ...half });
        out.push({ el, delay: delay + Math.random() * JITTER_MS });
      });
    }
  }
  return out;
}

// The screen breaks into low-poly shards: used when a run ends. options.tone is the run outcome.
export function shatter(layer, { tone = 'lose' } = {}) {
  const { colors, icon } = TONES[tone];
  const list = tiles(layer, colors);
  const emblem = mark(layer, icon);
  return {
    cover: () => Promise.all([...list.map(t => move(t.el, [GONE, FULL], 240, t.delay, OUT)), emblem.show(320)]),
    reveal: () => Promise.all([emblem.hide(), ...list.map(t => move(t.el, [FULL, GONE], 240, t.delay))]),
  };
}
