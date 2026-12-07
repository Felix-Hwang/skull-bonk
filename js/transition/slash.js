import { IN, move, OUT, piece } from './anim.js';
import { mark } from './mark.js';

const BANDS = ['var(--gold)', 'var(--coral)', 'linear-gradient(105deg, var(--indigo-dk) 0 38%, var(--indigo) 38% 62%, var(--indigo-dk) 62%)'];
const at = x => ({ transform: `translateX(${x}) skewX(-14deg)` });

// Three blades sweep across: used to jump straight back into a run.
export function slash(layer) {
  const bands = BANDS.map(background => piece(layer, 'tx-band', { background }));
  const emblem = mark(layer, 'sword');
  return {
    cover: () => Promise.all([...bands.map((el, i) => move(el, [at('-115%'), at('0%')], 300, i * 55, OUT)), emblem.show(220)]),
    reveal: () => Promise.all([emblem.hide(), ...bands.map((el, i) => move(el, [at('0%'), at('115%')], 300, (BANDS.length - 1 - i) * 55, IN))]),
  };
}
