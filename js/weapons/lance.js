import { hitBoss, hitEnemy } from '../combat.js';
import { fx } from '../fx/index.js';
import { lanceBlade, lanceEnd, lanceLaunch } from '../fx/shotfx.js';
import { eachInRadius, lv } from './targeting.js';
import { sfx } from '../audio/sfx.js';

const SPEED = 30, RANGE = 22, COOLDOWN = 1.8;
const COUNT = [1, 1, 2, 2, 3], DMG = [18, 22, 27, 33, 40];
const SPIRIT = [0.45, 0.95, 1.6], CORE = [1.2, 1.35, 1.6];

export const lance = {
  id: 'lance', icon: 'lance',
  levels: { dmg: DMG, count: COUNT },
  create({ enemies, boss, S, U }) {
    const list = [];
    let timer = 1;

    return {
      clear() { list.length = 0; timer = 1; },
      update(dt, w) {
        if ((timer -= dt) <= 0) {
          timer = COOLDOWN / U.rate;
          const n = lv(COUNT, w.lv) + U.amount;
          sfx('lance');
          for (let i = 0; i < n; i++) {
            const a = S.face + (i - (n - 1) / 2) * 0.14;
            lanceLaunch(S.x + Math.sin(a), S.y + 1.3, S.z + Math.cos(a), a, SPIRIT);
            list.push({ x: S.x, z: S.z, y: S.y + 1.3, a, d: 0, hit: new Set(), bossHit: false,
              trail: fx.ribbons.trail(SPIRIT, 0.45 * U.area), core: fx.ribbons.trail(CORE, 0.12 * U.area) });
          }
        }
        const dmg = lv(DMG, w.lv);
        for (let i = list.length - 1; i >= 0; i--) {
          const l = list[i], step = SPEED * dt;
          l.x += Math.sin(l.a) * step; l.z += Math.cos(l.a) * step; l.d += step;
          fx.ribbons.push(l.trail, l.x, l.y, l.z);
          fx.ribbons.push(l.core, l.x, l.y, l.z);
          eachInRadius(enemies, l.x, l.z, 1.2 * U.area, k => {
            if (l.hit.has(k)) return;
            l.hit.add(k);
            hitEnemy(enemies, k, dmg, { src: 'lance', fx: SPIRIT, knock: 0.8, fromX: l.x - Math.sin(l.a), fromZ: l.z - Math.cos(l.a) });
            for (let j = 0; j < 3; j++) fx.glow.emit(enemies.x[k], enemies.y[k] + 1, enemies.z[k], (Math.random() - 0.5) * 4, 2 + Math.random() * 2, (Math.random() - 0.5) * 4, 0.5, 0.35, 0, SPIRIT);
          });
          if (!l.bossHit && boss.on && Math.hypot(boss.x - l.x, boss.z - l.z) < 2) { l.bossHit = true; hitBoss(boss, dmg, 'lance', SPIRIT); }
          if (l.d > RANGE) { fx.ribbons.end(l.trail); fx.ribbons.end(l.core); lanceEnd(l.x, l.y, l.z, SPIRIT); list.splice(i, 1); }
        }
      },
      sync(dt, time) {
        for (const l of list) lanceBlade(l.x, l.y, l.z, l.a, time, U.area);
      },
    };
  },
};
