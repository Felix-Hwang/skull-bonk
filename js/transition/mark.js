import { icon } from '../icons.js';
import { move, OUT, piece } from './anim.js';

// Emblem stamped on top of a covered screen.
export function mark(layer, name) {
  const el = piece(layer, 'tx-mark');
  el.innerHTML = icon(name, 4);
  return {
    show: delay => move(el, [{ opacity: 0, scale: 0.3, rotate: '-30deg' }, { opacity: 1, scale: 1, rotate: '0deg' }], 220, delay, OUT),
    hide: () => move(el, [{ opacity: 1, scale: 1 }, { opacity: 0, scale: 1.5 }], 180),
  };
}
