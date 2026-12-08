import { STYLES } from './styles.js';
import { sfx } from '../audio/sfx.js';

// Full-screen cover between screens: the style covers, `mid` swaps the screen underneath, then it reveals.
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const BLOCKED_KEYS = new Set(['Escape', 'Enter', 'NumpadEnter', 'Space', 'KeyP', 'Tab', 'Digit1', 'Digit2', 'Digit3']);
const HOLD_MS = 70;
let busy = false;

export const isTransitioning = () => busy;

function blockKeys(e) {
  if (!busy || !BLOCKED_KEYS.has(e.code)) return;
  e.preventDefault();
  e.stopImmediatePropagation();
}

addEventListener('keydown', blockKeys, true);

// kind: 'iris' | 'slash' | 'shatter' | 'jaws' | 'crystals'. A request made during another transition swaps at once.
export async function transit(kind, mid, options = {}) {
  if (busy) { mid(); return; }
  busy = true;
  const from = document.activeElement;
  from?.blur();
  const layer = document.getElementById('wipe');
  layer.className = 'on';
  sfx(`wipe_${kind}`);
  try {
    const style = STYLES[reduced.matches ? 'fade' : kind](layer, options);
    await style.cover();
    // Restored under the cover so the next screen remembers where to return focus.
    from?.focus({ preventScroll: true });
    mid();
    await new Promise(r => setTimeout(r, HOLD_MS));
    await style.reveal();
  } finally {
    layer.replaceChildren();
    layer.className = '';
    busy = false;
  }
}
