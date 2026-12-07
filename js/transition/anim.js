export const SWING = 'cubic-bezier(.65, 0, .35, 1)';
export const IN = 'cubic-bezier(.55, 0, 1, .45)';
export const OUT = 'cubic-bezier(0, .55, .45, 1)';

// The timer is a fallback for throttled tabs, where animations may never report finished.
export async function move(el, frames, duration, delay = 0, easing = SWING) {
  const anim = el.animate(frames, { duration, delay, easing, fill: 'both' });
  await Promise.race([anim.finished.catch(() => {}), new Promise(r => setTimeout(r, duration + delay + 120))]);
}

export function piece(parent, className, style = {}) {
  const el = document.createElement('div');
  el.className = className;
  Object.assign(el.style, style);
  parent.append(el);
  return el;
}
