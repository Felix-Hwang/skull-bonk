import { IN, move, OUT, piece } from './anim.js';
import { mark } from './mark.js';

const COLUMN_W = 150, TIP = 70, STAGGER_MS = 130;
const TONES = [
  ['var(--indigo-hi)', 'var(--indigo)', 'var(--indigo-dk)'],
  ['var(--indigo)', 'var(--indigo-dk)', 'var(--ink)'],
];

function column(layer, i, count) {
  const el = piece(layer, 'tx-crystal', {
    left: `${i / count * 100}%`, width: `calc(${100 / count}% + 1px)`, top: `${-TIP}px`, height: `calc(100% + ${TIP * 2}px)`,
    clipPath: `polygon(50% 0, 100% ${TIP}px, 100% calc(100% - ${TIP}px), 50% 100%, 0 calc(100% - ${TIP}px), 0 ${TIP}px)`,
  });
  const [hi, c, lo] = TONES[i % TONES.length];
  Object.entries({ '--hi': hi, '--c': c, '--lo': lo }).forEach(([k, v]) => el.style.setProperty(k, v));
  return el;
}

const y = value => ({ transform: `translateY(${value})` });

// Soul crystals rise past the screen: used to move between menu screens.
export function crystals(layer) {
  const count = Math.max(4, Math.round(innerWidth / COLUMN_W));
  const columns = Array.from({ length: count }, (_, i) => column(layer, i, count));
  const soul = mark(layer, 'soul');
  const delay = i => i / (count - 1) * STAGGER_MS;
  return {
    cover: () => Promise.all([...columns.map((el, i) => move(el, [y('105%'), y('0%')], 250, delay(i), OUT)), soul.show(200)]),
    reveal: () => Promise.all([soul.hide(), ...columns.map((el, i) => move(el, [y('0%'), y('-105%')], 250, delay(i), IN))]),
  };
}
