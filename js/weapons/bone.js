import { hitBoss, hitEnemy } from '../combat.js';
import { fx } from '../fx/index.js';
import { COLORS } from '../fx/presets.js';
import { boneChips, boneLaunch } from '../fx/shotfx.js';
import { InstancedModel } from '../instancing.js';
import { lv, nearestTarget } from './targeting.js';
import { sfx } from '../audio/sfx.js';

const PMAX = 600, SPEED = 24, LIFE = 1.1;
const TRAIL = [1, 0.95, 0.8], TRAIL_EVO = [1.3, 0.85, 0.2];
const DMG = [10, 12, 14, 17, 20], COUNT = [1, 1, 2, 2, 3], PIERCE = [0, 1, 1, 2, 2];

export const bone = {
  id: 'bone', icon: 'bone',
  levels: { dmg: DMG, count: COUNT, pierce: PIERCE },
  evo: { item: 'twin' },
  create({ scene, model, enemies, boss, S, U }) {
    const f = () => new Float32Array(PMAX);
    const px = f(), py = f(), pz = f(), vx = f(), vz = f(), life = f();
    const pierce = new Int16Array(PMAX), lastHit = new Int32Array(PMAX), trail = new Int16Array(PMAX);
    const mesh = new InstancedModel(model('bone'), PMAX, scene);
    let count = 0, fireT = 0;

    const launch = (a, P, evo) => {
      if (count >= PMAX) return;
      const k = count++;
      px[k] = S.x; pz[k] = S.z; py[k] = S.y + 1.5;
      vx[k] = Math.sin(a) * SPEED; vz[k] = Math.cos(a) * SPEED;
      life[k] = LIFE; pierce[k] = P; lastHit[k] = -1;
      trail[k] = fx.ribbons.trail(evo ? TRAIL_EVO : TRAIL, evo ? 0.2 : 0.16);
    };

    const remove = k => {
      fx.ribbons.end(trail[k]);
      const L = --count;
      for (const a of [px, py, pz, vx, vz, life, pierce, lastHit, trail]) a[k] = a[L];
    };

    const step = (dt, level, groundAt) => {
      const dmg = lv(DMG, level);
      for (let k = 0; k < count; k++) {
        px[k] += vx[k] * dt; pz[k] += vz[k] * dt; life[k] -= dt;
        py[k] += (groundAt(px[k], pz[k]) + 0.9 - py[k]) * Math.min(1, dt * 6);
        fx.ribbons.push(trail[k], px[k], py[k], pz[k]);
        let done = false;
        enemies.forNear(px[k], pz[k], 1.4, e => {
          const dx = enemies.x[e] - px[k], dz = enemies.z[e] - pz[k];
          if (e === lastHit[k] || dx * dx + dz * dz >= 0.8 * enemies.scale[e] * U.area || enemies.hp[e] <= 0) return;
          hitEnemy(enemies, e, dmg, { src: 'bone', fx: COLORS.white, fromX: px[k] - vx[k], fromZ: pz[k] - vz[k] });
          boneChips(enemies.x[e], enemies.y[e] + 1, enemies.z[e], vx[k], vz[k]);
          lastHit[k] = e;
          if (pierce[k]-- <= 0) done = true;
          return true;
        });
        if (!done && boss.on && Math.hypot(boss.x - px[k], boss.z - pz[k]) < 1.8) { hitBoss(boss, dmg, 'bone', COLORS.white); done = true; }
        if (done || life[k] <= 0) { remove(k); k--; }
      }
    };

    return {
      clear() { count = 0; fireT = 0; mesh.commit(0); },
      // Returns the throw angle when a volley was fired, else null.
      update(dt, w, groundAt) {
        let thrown = null;
        if ((fireT -= dt) <= 0) {
          fireT = 0.8 / U.rate;
          const target = nearestTarget(enemies, boss, S, 22);
          if (target) {
            thrown = Math.atan2(target[0] - S.x, target[1] - S.z);
            boneLaunch(S.x + Math.sin(thrown) * 0.8, S.y + 1.5, S.z + Math.cos(thrown) * 0.8, thrown, w.evo);
            sfx('bone_throw', { rate: w.evo ? 0.82 : 1 });
            const n = lv(COUNT, w.lv) + U.amount, P = lv(PIERCE, w.lv) + U.pierce;
            for (let i = 0; i < n; i++) launch(thrown + (i - (n - 1) / 2) * 0.16, P, w.evo);
            if (w.evo) for (let i = 1; i < 8; i++) launch(thrown + i / 8 * Math.PI * 2, P, true);
          }
        }
        step(dt, w.lv, groundAt);
        return thrown;
      },
      sync(dt, time) {
        for (let k = 0; k < count; k++) mesh.set(k, px[k], py[k], pz[k], time * 18 + k, U.area);
        mesh.commit(count);
      },
    };
  },
};
