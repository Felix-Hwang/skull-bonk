import { hitBoss, hitEnemy } from '../combat.js';
import { fx } from '../fx/index.js';
import { boomerangCatch, boomerangGlint, boomerangWind } from '../fx/shotfx.js';
import { InstancedModel } from '../instancing.js';
import { eachInRadius, lv, nearestTarget } from './targeting.js';
import { sfx } from '../audio/sfx.js';

const MAX = 16, RANGE = 10, OUT_TIME = 0.55, COOLDOWN = 1.7;
const COUNT = [1, 1, 2, 2, 3], DMG = [12, 15, 18, 22, 26], SIZE = [1, 1.1, 1.2, 1.35, 1.5];
const WIND = [0.45, 1.2, 1.4];

export const boomerang = {
  id: 'boomerang', icon: 'boomerang',
  levels: { dmg: DMG, size: SIZE, count: COUNT },
  evo: { item: 'boots' },
  create({ scene, model, enemies, boss, S, U, map }) {
    const mesh = new InstancedModel(model('boomerang', 'bone'), MAX, scene);
    const list = [];
    let fireT = 0.5;

    const throwOne = (a, size) => {
      if (list.length >= MAX) return;
      list.push({ x: S.x, z: S.z, y: S.y + 1.2, a, t: 0, size, hit: new Map(), trail: fx.ribbons.trail(WIND, 0.3 * size) });
    };

    return {
      clear() { list.length = 0; fireT = 0.5; mesh.commit(0); },
      // Returns the throw angle when boomerangs were thrown at a target.
      update(dt, w) {
        let aimed = null;
        if ((fireT -= dt) <= 0) {
          fireT = COOLDOWN / U.rate;
          const target = nearestTarget(enemies, boss, S, 16);
          if (target) aimed = Math.atan2(target[0] - S.x, target[1] - S.z);
          const base = aimed ?? S.face;
          const n = lv(COUNT, w.lv) + U.amount, size = lv(SIZE, w.lv) * U.area;
          for (let i = 0; i < n; i++) throwOne(base + (i - (n - 1) / 2) * 0.5, size);
          sfx('boomerang', { rate: w.evo ? 0.82 : 1 });
        }
        const dmg = lv(DMG, w.lv);
        for (let i = list.length - 1; i >= 0; i--) {
          const b = list[i];
          b.t += dt;
          const out = b.t < OUT_TIME;
          if (out) {
            const v = RANGE / OUT_TIME * 1.6 * (1 - b.t / OUT_TIME);
            b.x += Math.sin(b.a) * v * dt; b.z += Math.cos(b.a) * v * dt;
          } else {
            const dx = S.x - b.x, dz = S.z - b.z, d = Math.hypot(dx, dz) || 1, v = Math.min(26, 8 + (b.t - OUT_TIME) * 40);
            b.x += dx / d * v * dt; b.z += dz / d * v * dt;
            if (d < 1) { fx.ribbons.end(b.trail); boomerangCatch(b.x, b.y, b.z, WIND); sfx('catch'); list.splice(i, 1); continue; }
          }
          b.y = map.groundAt(b.x, b.z) + 1.1;
          fx.ribbons.push(b.trail, b.x, b.y, b.z);
          if (Math.random() < 0.5) boomerangGlint(b.x, b.y, b.z, WIND);
          const r = 1.1 * b.size;
          eachInRadius(enemies, b.x, b.z, r, k => {
            if ((b.hit.get(k) ?? -1) > b.t - 0.4) return;
            b.hit.set(k, b.t);
            hitEnemy(enemies, k, dmg, { src: 'boomerang', fx: WIND, fromX: b.x, fromZ: b.z });
          });
          if (w.evo) eachInRadius(enemies, b.x, b.z, 3.5, k => {
            enemies.kx[k] += (b.x - enemies.x[k]) * dt * 10; enemies.kz[k] += (b.z - enemies.z[k]) * dt * 10;
          });
          if (boss.on && Math.hypot(boss.x - b.x, boss.z - b.z) < 2 && (b.hit.get(-2) ?? -1) < b.t - 0.4) {
            b.hit.set(-2, b.t); hitBoss(boss, dmg, 'boomerang', WIND);
          }
        }
        return aimed;
      },
      sync(dt, time, w) {
        list.forEach((b, i) => {
          mesh.set(i, b.x, b.y, b.z, time * 22 + i, b.size * 1.3);
          boomerangWind(b.x, b.y, b.z, time, i, b.size, w.evo);
        });
        mesh.commit(list.length);
      },
    };
  },
};
