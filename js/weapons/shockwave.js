import { hitBoss, hitEnemy } from '../combat.js';
import { shockwave as waveFx } from '../fx/areafx.js';
import { COLORS } from '../fx/presets.js';
import { addShake } from '../fx/shake.js';
import { eachInRadius, lv } from './targeting.js';
import { sfx } from '../audio/sfx.js';

const RADIUS = [4, 5, 6, 7, 8], DMG = [14, 20, 26, 32, 40], COOLDOWN = [3, 2.8, 2.6, 2.4, 2.2];

export const shockwave = {
  id: 'shockwave', icon: 'shockwave',
  levels: { dmg: DMG, radius: RADIUS, cooldown: COOLDOWN },
  evo: { item: 'hammer' },
  create({ enemies, boss, S, U, map }) {
    let timer = 1;
    return {
      clear() { timer = 1; },
      update(dt, w) {
        if ((timer -= dt) > 0) return;
        timer = lv(COOLDOWN, w.lv) / U.rate;
        const r = lv(RADIUS, w.lv) * U.area * (w.evo ? 1.5 : 1), dmg = lv(DMG, w.lv);
        eachInRadius(enemies, S.x, S.z, r, k => {
          hitEnemy(enemies, k, dmg, { src: 'shockwave', fx: COLORS.white, knock: 2.2 });
          if (w.evo) enemies.shock[k] = 1;
        });
        if (boss.on && Math.hypot(boss.x - S.x, boss.z - S.z) < r) hitBoss(boss, dmg, 'shockwave', COLORS.white);
        waveFx(S.x, map.groundAt(S.x, S.z), S.z, r, w.evo);
        sfx('shockwave', { rate: w.evo ? 0.82 : 1 });
        if (w.evo) addShake(0.3);
      },
      sync() {},
    };
  },
};
