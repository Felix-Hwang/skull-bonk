import { unlockedTiers } from './enemies/types.js';
import { fx } from './fx/index.js';
import { addShake } from './fx/shake.js';
import { showBanner } from './hud.js';
import { t } from './i18n/index.js';
import { sfx } from './audio/sfx.js';

const FIRST = 195, EVERY = 50, EVERY_ENDLESS = 35, WARN = 1.2, RADIUS = 14, HP_SCALE = 0.6;
const BASE_COUNT = 24, MAX_COUNT = 40, DANGER = [1, 0.25, 0.2];

// Scheduled enemy set pieces: a closed ring that spawns around the player after a short warning.
export function createWaves(enemies) {
  let next = FIRST, fireAt = 0;

  const count = S => Math.min(MAX_COUNT, BASE_COUNT + Math.floor((S.t - FIRST) / 60) * 4);
  const tier = S => Math.max(0, unlockedTiers(S.t) - 3);

  return {
    clear() { next = FIRST; fireAt = 0; },
    update(S) {
      if (!fireAt && S.t >= next) {
        fireAt = S.t + WARN;
        showBanner(t('banner.ring'), true);
        sfx('ring_warning');
        fx.rings.telegraph(S.x, S.y, S.z, RADIUS, DANGER, WARN);
        addShake(0.15);
      } else if (fireAt && S.t >= fireAt) {
        enemies.spawnRing(S, S.x, S.z, count(S), RADIUS, tier(S), HP_SCALE);
        sfx('ring_spawn');
        fireAt = 0;
        next = S.t + (S.endless ? EVERY_ENDLESS : EVERY);
      }
    },
  };
}
