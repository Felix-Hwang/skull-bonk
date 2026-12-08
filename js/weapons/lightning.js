import { hitBoss, hitEnemy } from '../combat.js';
import { fx } from '../fx/index.js';
import { COLORS, lightning as boltFx } from '../fx/presets.js';
import { lightningCast, lightningStrike } from '../fx/shotfx.js';
import { lv, nearestEnemy } from './targeting.js';
import { sfx } from '../audio/sfx.js';

const CHAINS = [3, 4, 5, 6, 7], DMG = [16, 20, 24, 28, 34], COOLDOWN = 1.4, FIRST_RANGE = 14, JUMP_RANGE = 6;

export const lightning = {
  id: 'lightning', icon: 'lightning',
  levels: { dmg: DMG, chains: CHAINS },
  evo: { item: 'frost' },
  create({ enemies, boss, S, U }) {
    let timer = 0.8;
    return {
      clear() { timer = 0.8; },
      update(dt, w) {
        if ((timer -= dt) > 0) return;
        timer = COOLDOWN / U.rate;
        const dmg = lv(DMG, w.lv), chains = lv(CHAINS, w.lv) + U.amount + (w.evo ? 3 : 0);
        const color = w.evo ? [0.75, 1.1, 1.7] : COLORS.cyan;
        let x = S.x, y = S.y + 1.6, z = S.z;
        const hit = new Set();
        let k = nearestEnemy(enemies, x, z, FIRST_RANGE);
        if (k === -1 && boss.on && Math.hypot(boss.x - x, boss.z - z) < FIRST_RANGE) {
          boltFx(x, y, z, boss.x, boss.y + 3, boss.z, color, 0.3);
          sfx('lightning', { rate: w.evo ? 0.82 : 1 });
          hitBoss(boss, dmg * 2, 'lightning', color);
          return;
        }
        if (k !== -1) {
          lightningCast(x, y, z, color);
          sfx('lightning', { rate: w.evo ? 0.82 : 1 });
          fx.lights.flash(enemies.x[k], enemies.y[k] + 2, enemies.z[k], [0.5, 0.8, 1], 35, 0.15, 14);
        }
        for (let i = 0; i < chains && k !== -1; i++) {
          const tx = enemies.x[k], ty = enemies.y[k] + 1 * enemies.scale[k], tz = enemies.z[k];
          boltFx(x, y, z, tx, ty, tz, color, 0.24);
          hitEnemy(enemies, k, dmg, { src: 'lightning', fx: color, knock: 0.4, fromX: x, fromZ: z });
          lightningStrike(tx, ty, tz, color, w.evo);
          enemies.shock[k] = 0.35;
          if (w.evo) enemies.freeze[k] = 0.6;
          hit.add(k);
          x = tx; y = ty; z = tz;
          k = nearestEnemy(enemies, x, z, JUMP_RANGE, hit);
        }
      },
      sync() {},
    };
  },
};
