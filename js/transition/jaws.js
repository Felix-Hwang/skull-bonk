import { IN, move, OUT, piece } from './anim.js';

const TOOTH_H = 34, TOOTH_W = 64, RIM = 8, BOUNCE = 10;

// Zigzag edge shared by both jaws, so the teeth interlock exactly when closed.
function edge(count, odd, even) {
  return Array.from({ length: count * 2 + 1 }, (_, i) => `${(i / (count * 2) * 100).toFixed(2)}% ${i % 2 ? odd : even}`);
}

function jaw(layer, side) {
  const upper = side === 'top';
  const count = Math.max(5, Math.round(innerWidth / TOOTH_W));
  const el = piece(layer, 'tx-jaw', { [side]: '0', height: `calc(50% + ${TOOTH_H / 2}px)` });
  const shape = upper
    ? ['0 0', '100% 0', ...edge(count, '100%', `calc(100% - ${TOOTH_H}px)`).reverse()]
    : [...edge(count, `${TOOTH_H}px`, '0px'), '100% 100%', '0 100%'];
  const clipPath = `polygon(${shape.join(', ')})`;
  piece(el, '', { clipPath, background: 'var(--gold)', transform: `translateY(${upper ? RIM : -RIM}px)` });
  piece(el, '', { clipPath, background: `linear-gradient(${upper ? 158 : 338}deg, var(--indigo) 0 30%, var(--ink) 30%)` });
  return el;
}

const y = value => ({ transform: `translateY(${value})` });

async function bite(el, direction) {
  await move(el, [y(`${direction * 110}%`), y('0px')], 300, 0, IN);
  await move(el, [y('0px'), y(`${direction * BOUNCE}px`), y('0px')], 130, 0, OUT);
}

// Skull jaws bite the screen shut: used to go back to the main menu.
export function jaws(layer) {
  const lower = jaw(layer, 'bottom'), upper = jaw(layer, 'top');
  return {
    cover: () => Promise.all([bite(upper, -1), bite(lower, 1)]),
    reveal: () => Promise.all([move(upper, [y('0px'), y('-110%')], 340), move(lower, [y('0px'), y('110%')], 340)]),
  };
}
