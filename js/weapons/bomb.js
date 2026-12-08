import { hitBoss, hitEnemy } from '../combat.js';
import { bombCluster, bombFuse, bombMarker } from '../fx/areafx.js';
import { COLORS, explosion } from '../fx/presets.js';
import { InstancedModel } from '../instancing.js';
import { crowdedPoint, eachInRadius, lv } from './targeting.js';
import { sfx } from '../audio/sfx.js';

const MAX = 32, FLIGHT = 0.75, COOLDOWN = 2.6;
const FIRE = [1.8, 0.55, 0.06];
const RADIUS = [3, 3.5, 4, 4.5, 5], DMG = [30, 38, 46, 56, 70], COUNT = [1, 1, 2, 2, 3];

export const bomb = {
  id: 'bomb', icon: 'bomb',
  levels: { dmg: DMG, radius: RADIUS, count: COUNT },
  evo: { item: 'boomskull' },
  create({ scene, model, enemies, boss, S, U, map }) {
    const mesh = new InstancedModel(model('skull_bomb', 'guard_skull'), MAX, scene);
    const list = [];
    let timer = 1.2;

    const lob = (x0, z0, y0, x1, z1, radius, dmg, child) => {
      if (list.length >= MAX) return;
      const flight = child ? 0.45 : FLIGHT, y1 = map.groundAt(x1, z1);
      list.push({ x0, z0, y0, x1, z1, y1, t: 0, flight, radius, dmg, child, x: x0, y: y0, z: z0 });
      bombMarker(x1, y1, z1, radius, flight);
    };

    const blow = (b, evo) => {
      explosion(b.x1, b.y1, b.z1, b.radius, b.child ? COLORS.gold : FIRE);
      sfx('explosion', { x: b.x1, z: b.z1, rate: b.child ? 1.3 : 1 });
      if (b.child) bombCluster(b.x1, b.y1, b.z1, b.radius);
      eachInRadius(enemies, b.x1, b.z1, b.radius, k => hitEnemy(enemies, k, b.dmg, { src: 'bomb', fx: COLORS.orange, knock: 2.5, fromX: b.x1, fromZ: b.z1 }));
      if (boss.on && Math.hypot(boss.x - b.x1, boss.z - b.z1) < b.radius + 1) hitBoss(boss, b.dmg, 'bomb', COLORS.orange);
      if (evo && !b.child) for (let i = 0; i < 3; i++) {
        const a = Math.random() * Math.PI * 2, d = b.radius * (0.8 + Math.random() * 0.6);
        lob(b.x1, b.z1, b.y1 + 0.5, b.x1 + Math.cos(a) * d, b.z1 + Math.sin(a) * d, b.radius * 0.6, b.dmg * 0.5, true);
      }
    };

    return {
      clear() { list.length = 0; timer = 1.2; mesh.commit(0); },
      update(dt, w) {
        if ((timer -= dt) <= 0) {
          timer = COOLDOWN / U.rate;
          const n = lv(COUNT, w.lv) + U.amount, before = list.length;
          for (let i = 0; i < n; i++) {
            const p = crowdedPoint(enemies, S, 16);
            if (p) lob(S.x, S.z, S.y + 1.6, p[0], p[1], lv(RADIUS, w.lv) * U.area, lv(DMG, w.lv), false);
          }
          if (list.length > before) sfx('bomb_throw');
        }
        for (let i = list.length - 1; i >= 0; i--) {
          const b = list[i], p = (b.t += dt) / b.flight;
          if (p >= 1) { blow(b, w.evo); list.splice(i, 1); continue; }
          b.x = b.x0 + (b.x1 - b.x0) * p; b.z = b.z0 + (b.z1 - b.z0) * p;
          b.y = b.y0 + (b.y1 - b.y0) * p + Math.sin(p * Math.PI) * (b.child ? 2.5 : 5);
          if (Math.random() < 0.7) bombFuse(b.x, b.y, b.z);
        }
      },
      sync(dt, time) {
        list.forEach((b, i) => mesh.set(i, b.x, b.y, b.z, time * 8 + i, b.child ? 0.7 : 1));
        mesh.commit(list.length);
      },
    };
  },
};
