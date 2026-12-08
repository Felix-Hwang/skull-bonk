import { fx } from './fx/index.js';
import { chestFireworks, chestReveal } from './fx/celebrate.js';
import { COLORS, dust } from './fx/presets.js';
import { elasticOut, wobble } from './fx/ease.js';
import { addShake } from './fx/shake.js';
import { hitstop, slowmo } from './fx/time.js';
import { InstancedModel } from './instancing.js';
import { kickFov } from './fx/punch.js';
import { sfx } from './audio/sfx.js';

const MAX = 12, MAP_MAX = 3, FALL_H = 26, FALL_TIME = 0.9, PICK_R = 1.5;
const FOV_KICK = [4, 5, 6.5, 8];
const SIZE = 1.3, POP_TIME = 0.35;

// [width, height] scale: pops in, stretches while falling, wobbles after the landing.
function chestShape(c) {
  const s = SIZE * elasticOut(Math.min(1, c.t / POP_TIME));
  if (!c.landed) return c.h > 1 ? [s * 0.9, s * 1.15] : [s, s];
  const w = wobble(c.t - c.landT) * 0.3;
  return [s * (1 + w * 0.6), s * (1 - w)];
}

// World chests: sky drops on a timer plus drops from elites and bosses. onOpen(chest) runs the reward flow.
export function createChests(scene, model, map, onOpen) {
  const mesh = new InstancedModel(model, MAX, scene);
  const list = [];
  let timer = 20;

  const place = S => {
    for (let i = 0; i < 12; i++) {
      const a = Math.random() * Math.PI * 2, r = 15 + Math.random() * 20;
      const p = map.pushOut({ x: S.x + Math.cos(a) * r, z: S.z + Math.sin(a) * r }, 1);
      if (Math.hypot(p.x - S.x, p.z - S.z) > 10) return p;
    }
    return null;
  };

  const add = (x, z, h, natural) => {
    if (list.length >= MAX) return;
    const y = map.groundAt(x, z);
    list.push({ x, z, y, h, vy: 0, t: 0, landT: 0, landed: false, natural, open: false, trail: h > 3 ? fx.ribbons.trail(COLORS.orange, 0.6) : -1 });
    if (h > 3) {
      fx.rings.telegraph(x, y, z, 1.6, [1, 0.8, 0.3], FALL_TIME);
      sfx('chest_fall', { x, z });
    }
  };

  const land = c => {
    c.landed = true; c.h = 0; c.landT = c.t;
    fx.ribbons.end(c.trail);
    dust(c.x, c.y, c.z, 12, 1.4);
    fx.rings.ring(c.x, c.y, c.z, 4, COLORS.gold, 0.45);
    addShake(c.natural ? 0.3 : 0.12);
    sfx('chest_land', { x: c.x, z: c.z });
  };

  return {
    get list() { return list; },
    clear() { list.length = 0; timer = 20; },
    drop(x, z) { add(x, z, 1.5, false); },
    update(dt, S) {
      if ((timer -= dt) <= 0) {
        timer = 25 + Math.random() * 15;
        if (list.filter(c => c.natural).length < MAP_MAX) { const p = place(S); if (p) add(p.x, p.z, FALL_H, true); }
      }
      for (let i = list.length - 1; i >= 0; i--) {
        const c = list[i];
        c.t += dt;
        if (!c.landed) {
          c.h = Math.max(0, c.h - (c.natural ? FALL_H / FALL_TIME : 6) * dt);
          fx.ribbons.push(c.trail, c.x, c.y + c.h + 0.5, c.z);
          if (c.natural) fx.glow.emit(c.x, c.y + c.h + 0.5, c.z, (Math.random() - 0.5) * 2, 2, (Math.random() - 0.5) * 2, 0.4, 0.6, 0, COLORS.orange);
          if (c.h <= 0) land(c);
          continue;
        }
        if (Math.random() < dt * 6) fx.glow.emit(c.x + (Math.random() - 0.5), c.y + 0.4, c.z + (Math.random() - 0.5), 0, 1.4, 0, 0.8, 0.3, 0, COLORS.gold);
        if (Math.hypot(S.x - c.x, S.z - c.z) < PICK_R && Math.abs(S.y - c.y) < 2) { list.splice(i, 1); onOpen(c); break; }
      }
    },
    sync(time) {
      list.forEach((c, i) => {
        const bob = c.landed ? Math.abs(Math.sin(time * 3 + i)) * 0.12 : 0;
        const [sx, sy] = chestShape(c);
        mesh.set(i, c.x, c.y + c.h + bob, c.z, c.landed ? Math.sin(time * 1.5 + i) * 0.3 : time * 6, sx, sy);
      });
      mesh.commit(list.length);
    },
  };
}

let burst = null;

// Opening a chest: hit-stop, FOV kick and the big firework burst for its rarity.
export function chestBurst(x, y, z, rarity, color, hasBox) {
  burst = { x, y, z, color };
  if (hasBox) fx.chest.play(x, y, z, Math.atan2(fx.camera.position.x - x, fx.camera.position.z - z));
  hitstop(0.1);
  slowmo(0.15, 0.12);
  kickFov(FOV_KICK[rarity]);
  chestFireworks(x, y, z, rarity, color);
}

// Second burst at the same spot when the overlay reveals the reward.
export function chestRevealBurst(rarity) {
  if (burst) chestReveal(burst.x, burst.y, burst.z, rarity, burst.color);
}
