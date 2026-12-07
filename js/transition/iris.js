import { move, piece } from './anim.js';
import { mark } from './mark.js';

const RINGS = ['var(--gold)', 'var(--indigo)', 'var(--ink)'];
const at = radius => ({ clipPath: `circle(${radius} at 50% 50%)` });

// Concentric rings close on the hero: used when a run starts.
export function iris(layer) {
  const rings = RINGS.map(color => piece(layer, 'tx-full', { background: color }));
  const skull = mark(layer, 'skull');
  return {
    cover: () => Promise.all([...rings.map((el, i) => move(el, [at('0%'), at('75%')], 340, i * 60)), skull.show(220)]),
    reveal: () => Promise.all([skull.hide(), ...rings.map((el, i) => move(el, [at('75%'), at('0%')], 340, (RINGS.length - 1 - i) * 60))]),
  };
}
