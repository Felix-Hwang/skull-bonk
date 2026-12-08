import { sfx } from './audio/sfx.js';

const STEP = 0.6, FROM = 3;
// Each number eases in, holds, then fades out just before the next one.
const POP = [
  { scale: 1.3, opacity: 0, easing: 'cubic-bezier(.2, .8, .2, 1)' },
  { scale: 1, opacity: 1, offset: 0.3 },
  { scale: 1, opacity: 1, offset: 0.75 },
  { scale: 0.92, opacity: 0 },
];

// 3-2-1 overlay shown after leaving the pause menu; onDone runs when it reaches zero.
export function createCountdown(el, onDone) {
  let left = 0, shown = 0;

  const show = n => {
    if (n === shown) return;
    shown = n;
    el.textContent = n;
    sfx('count');
    el.animate(POP, { duration: STEP * 1000, fill: 'forwards' });
  };

  return {
    start() {
      left = STEP * FROM;
      shown = 0;
      el.classList.remove('hidden');
      show(FROM);
    },
    cancel() {
      left = 0;
      shown = 0;
      el.classList.add('hidden');
    },
    tick(dt) {
      if (left <= 0) return;
      left -= dt;
      if (left > 0) { show(Math.ceil(left / STEP)); return; }
      this.cancel();
      sfx('go');
      onDone();
    },
  };
}
