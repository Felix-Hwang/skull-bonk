import { hitBoss, hitEnemy } from '../combat.js';
import { fx } from '../fx/index.js';
import { COLORS } from '../fx/presets.js';
import { orbHalo, orbSpark, shieldHalo } from '../fx/shotfx.js';
import { InstancedModel } from '../instancing.js';
import { eachInRadius, lv } from './targeting.js';
import { sfx } from '../audio/sfx.js';

const MAX = 24, COUNT = [2, 3, 4, 5, 6], DMG = [9, 11, 13, 15, 18], SHIELD_TIME = 10;
const GREEN = [0.15, 1.3, 0.55];

export const orbs = {
  id: 'orbs', icon: 'skull',
  levels: { dmg: DMG, count: COUNT },
  evo: { item: 'shield' },
  create({ scene, model, enemies, boss, S, U }) {
    const mesh = new InstancedModel(model('guard_skull'), MAX, scene);
    const trails = [];
    let tick = 0, shieldT = 0;

    const slots = new Float32Array(MAX * 4);
    let used = 0;

    const fillRing = (count, radius, speed) => {
      for (let i = 0; i < count && used < MAX; i++, used++) {
        const a = S.t * speed + i / count * Math.PI * 2, o = used * 4;
        slots[o] = S.x + Math.cos(a) * radius; slots[o + 1] = S.y + 1.2; slots[o + 2] = S.z + Math.sin(a) * radius; slots[o + 3] = a;
      }
    };

    const layout = w => {
      const n = lv(COUNT, w.lv) + U.amount;
      used = 0;
      fillRing(n, 3 * U.area, 2.6);
      if (w.evo) fillRing(n, 5 * U.area, -1.8);
      return used;
    };

    return {
      clear() { tick = 0; shieldT = 0; trails.length = 0; mesh.commit(0); },
      update(dt, w) {
        if (w.evo && S.shield < 1 && (shieldT += dt) > SHIELD_TIME) { S.shield = 1; shieldT = 0; sfx('shield_up'); }
        if ((tick -= dt) > 0) return;
        tick = 0.3 / U.rate;
        const dmg = lv(DMG, w.lv);
        for (let i = 0, count = layout(w); i < count; i++) {
          const ox = slots[i * 4], oz = slots[i * 4 + 2];
          eachInRadius(enemies, ox, oz, 1.1 * U.area, k => {
            hitEnemy(enemies, k, dmg, { src: 'orbs', fx: GREEN, fromX: S.x, fromZ: S.z, noNumber: true });
            orbSpark(enemies.x[k], enemies.y[k] + 1, enemies.z[k], GREEN);
            sfx('orbs', { rate: w.evo ? 0.82 : 1 });
          });
          if (boss.on && Math.hypot(boss.x - ox, boss.z - oz) < 1.8) hitBoss(boss, dmg, 'orbs', GREEN);
        }
      },
      sync(dt, time, w) {
        const count = layout(w);
        while (trails.length < count) trails.push(fx.ribbons.trail(GREEN, 0.22));
        for (let i = 0; i < count; i++) {
          const x = slots[i * 4], y = slots[i * 4 + 1], z = slots[i * 4 + 2];
          mesh.set(i, x, y, z, -slots[i * 4 + 3], U.area);
          fx.ribbons.push(trails[i], x, y, z);
          orbHalo(x, y, z, time, i, U.area, i >= count / 2 && w.evo);
          if (!S.paused && Math.random() < 0.2) fx.glow.emit(x, y, z, 0, 0.8, 0, 0.4, 0.32, 0, COLORS.green);
        }
        if (w.evo && S.shield > 0) shieldHalo(S.x, S.y, S.z, time);
        mesh.commit(count);
      },
    };
  },
};
