import { move, piece } from './anim.js';
import { crystals } from './crystals.js';
import { iris } from './iris.js';
import { jaws } from './jaws.js';
import { shatter } from './shatter.js';
import { slash } from './slash.js';

// Reduced-motion replacement for every style.
function fade(layer) {
  const el = piece(layer, 'tx-full', { background: 'var(--ink)' });
  return {
    cover: () => move(el, [{ opacity: 0 }, { opacity: 1 }], 200),
    reveal: () => move(el, [{ opacity: 1 }, { opacity: 0 }], 200),
  };
}

export const STYLES = { iris, slash, shatter, jaws, crystals, fade };
