import { InstancedModel } from '../instancing.js';
import { fx } from '../fx/index.js';
import { COLORS } from '../fx/presets.js';
import { sfx } from '../audio/sfx.js';

const MAX = 24, SPEED = 9, LIFE = 3.5, GAP = 0.15;

// Enemy projectiles (the dullahan's head, ghost wisps): fly straight at the player's position.
export function createShots(scene, model) {
  const mesh = new InstancedModel(model, MAX, scene);
  const list = [];
  let lastFire = -1;

  return {
    clear() { list.length = 0; lastFire = -1; },
    // Returns false when throttled so a crowd of dullahans cannot flood the screen.
    fire(x, y, z, S, dmg, { speed = SPEED, color = COLORS.purple, scale = 1, src = 'shot' } = {}) {
      if (list.length >= MAX || S.t - lastFire < GAP) return false;
      lastFire = S.t;
      sfx(src === 'ghost' ? 'shot_wisp' : 'shot_head', { x, z });
      const dx = S.x - x, dz = S.z - z, d = Math.hypot(dx, dz) || 1;
      list.push({ x, y, z, vx: dx / d * speed, vz: dz / d * speed, vy: (S.y + 1 - y) / (d / speed), life: LIFE, dmg, color, scale, src,
        trail: fx.ribbons.trail(color, 0.22 * scale) });
      return true;
    },
    update(dt, S, groundAt, hurtPlayer) {
      for (let i = list.length - 1; i >= 0; i--) {
        const p = list[i];
        p.x += p.vx * dt; p.z += p.vz * dt; p.y += p.vy * dt; p.life -= dt;
        fx.ribbons.push(p.trail, p.x, p.y, p.z);
        const hit = Math.hypot(S.x - p.x, S.z - p.z) < 0.9 && Math.abs(S.y + 1 - p.y) < 1.4;
        if (hit) hurtPlayer(p.dmg, -1, p.src);
        if (hit || p.life <= 0 || p.y < groundAt(p.x, p.z)) {
          fx.ribbons.end(p.trail);
          fx.glow.emit(p.x, p.y, p.z, 0, 1, 0, 0.3, 1.4, 0, p.color);
          list.splice(i, 1);
        }
      }
    },
    sync(time) {
      list.forEach((p, i) => mesh.set(i, p.x, p.y, p.z, time * 10 + i, p.scale));
      mesh.commit(list.length);
    },
  };
}
