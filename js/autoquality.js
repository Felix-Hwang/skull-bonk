import { fx } from './fx/index.js';
import { LADDER, LADDER_AT, startQuality, settings } from './settings.js';

const SLOW = 1 / 45, FAST = 1 / 58, SLOW_FOR = 3, FAST_FOR = 12, COOLDOWN = 5, WARMUP = 3, RETRY_AFTER = 90;

// Walks LADDER down when frames run long and back up when there is headroom; a pinned setting disables it.
export function createAutoQuality(view, isTouch) {
  let level = 0, avg = 1 / 60, slow = 0, fast = 0, cooldown = WARMUP, clock = 0;
  const blockedUntil = [];

  const apply = () => {
    const q = LADDER[level];
    fx.q = q.fx;
    view.post?.setBloom(q.bloom);
    view.scale = q.res;
    view.resize();
  };

  const step = delta => {
    level += delta;
    avg = 1 / 60; slow = fast = 0; cooldown = COOLDOWN;
    apply();
  };

  return {
    // Applies the configured quality (called on boot and when the setting changes).
    configure() {
      level = LADDER_AT[startQuality(isTouch)];
      blockedUntil.length = 0;
      avg = 1 / 60; slow = fast = 0; cooldown = WARMUP;
      apply();
    },
    restart() { avg = 1 / 60; slow = fast = 0; cooldown = WARMUP; },
    update(dt, playing) {
      if (settings.quality || !playing) return;
      clock += dt;
      avg += (dt - avg) * 0.1;
      if ((cooldown -= dt) > 0) return;
      slow = avg > SLOW ? slow + dt : 0;
      fast = avg < FAST ? fast + dt : 0;
      if (slow > SLOW_FOR && level > 0) { blockedUntil[level] = clock + RETRY_AFTER; step(-1); }
      else if (fast > FAST_FOR && level < LADDER.length - 1 && !(blockedUntil[level + 1] > clock)) step(1);
    },
  };
}
