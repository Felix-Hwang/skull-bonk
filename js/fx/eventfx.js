import { takeBudget } from './budget.js';
import { rnd, TAU } from './emit.js';
import { after, fx, n } from './index.js';
import { COLORS, dustColumn, lightning } from './presets.js';
import { kickFov } from './punch.js';
import { addShake } from './shake.js';
import { F_TWINKLE } from './sprites.js';

const RISING = [1.4, 1.1, 0.35], STRIKE_GAP = 0.42;

// Level up. The card screen freezes effects about 0.1 s in, so everything starts large enough to read as a still.
export function levelUp(x, y, z) {
  fx.mesh.spawn('sigil', x, y + 0.15, z, COLORS.gold, { s0: 3.2, s1: 4.4, h0: 1, h1: 1, life: 1.2, spin: 1.8, hold: true });
  fx.mesh.spawn('column', x, y, z, COLORS.gold, { s0: 1.7, s1: 2.2, h0: 6, h1: 10, life: 1.1, spin: 2, alpha: 0.7, hold: true });
  fx.mesh.spawn('swirl', x, y, z, RISING, { s0: 1.5, s1: 1.9, h0: 2.8, h1: 4.6, life: 1.1, spin: 7, hold: true });
  fx.mesh.spawn('rays', x, y + 0.3, z, RISING, { s0: 4, s1: 7.5, h0: 1, h1: 1, life: 0.8, spin: 0.8, alpha: 0.65 });
  fx.mesh.spawn('crown', x, y, z, COLORS.gold, { s0: 2, s1: 7, h0: 2, h1: 2.6, life: 0.55 });
  fx.flip.play('flare', x, y + 2.6, z, RISING, 3.4, { life: 0.7, rot: 0 });
  for (let i = 0; i < 2; i++) after(i * 0.16, () => fx.rings.ring(x, y, z, 6 + i * 2.5, COLORS.gold, 0.6));
  for (let i = 0; i < n(28); i++) {
    const a = Math.random() * TAU, d = Math.random() * 1.6;
    fx.glow.emit(x + Math.cos(a) * d, y + Math.random() * 2, z + Math.sin(a) * d, 0, 5 + Math.random() * 8, 0, 1, 0.4, 0, COLORS.gold, { drag: 1.5, flags: F_TWINKLE });
  }
  fx.lights.flash(x, y + 2, z, [1, 0.85, 0.4], 40, 0.5, 18);
  fx.post?.flash([1, 0.95, 0.8], 0.22);
  fx.post?.punch(0.04);
  kickFov(5);
  addShake(0.2);
}

export function healBurst(x, y, z) {
  if (takeBudget('healRing', 1)) {
    fx.rings.ring(x, y, z, 2.2, COLORS.green, 0.45);
    fx.mesh.spawn('swirl', x, y, z, COLORS.green, { s0: 1.2, s1: 0.8, h0: 1, h1: 2.8, life: 0.7, spin: 5 });
  }
  for (let i = 0; i < n(10); i++) {
    fx.glow.emit(x + rnd(0.7), y + 0.2 + Math.random() * 0.8, z + rnd(0.7), 0, 2 + Math.random() * 2, 0, 0.8, 0.36, 0.1, COLORS.green, { drag: 1, flags: F_TWINKLE });
  }
}

export function shieldBreak(x, y, z) {
  fx.mesh.spawn('dome', x, y, z, COLORS.blue, { s0: 1.3, s1: 3.2, h0: 2.2, h1: 3, life: 0.35 });
  for (let i = 0; i < 8; i++) {
    const a = i / 8 * TAU;
    fx.mesh.spawn('shard', x + Math.sin(a) * 1.4, y + 1, z + Math.cos(a) * 1.4, COLORS.blue, { yaw: a, tilt: 1.4, s0: 0.8, s1: 0.4, life: 0.4 });
  }
  fx.rings.ring(x, y, z, 3, COLORS.blue, 0.4);
}

export function magnetVortex(x, y, z) {
  fx.mesh.spawn('swirl', x, y, z, COLORS.green, { s0: 9, s1: 1, h0: 1.5, h1: 4, life: 0.9, spin: -9, alpha: 0.7 });
  fx.rings.ring(x, y, z, 30, COLORS.green, 0.8);
}

export function shrineUse(x, y, z, color) {
  fx.mesh.spawn('sigil', x, y + 0.2, z, color, { s0: 2, s1: 5.5, h0: 1, h1: 1, life: 1.2, spin: 2, hold: true });
  fx.mesh.spawn('column', x, y, z, color, { s0: 1.8, s1: 2.4, h0: 4, h1: 13, life: 1.2, spin: 1.5, alpha: 0.8, hold: true });
  fx.mesh.spawn('swirl', x, y, z, color, { s0: 2.4, s1: 1.2, h0: 2, h1: 6, life: 1, spin: 6 });
  fx.rings.ring(x, y, z, 6, color, 0.6);
}

export function bossArrive(x, y, z) {
  fx.post?.darken(0.35);
  after(2.1, () => fx.post?.darken(0));
  fx.mesh.spawn('sigil', x, y + 0.2, z, COLORS.red, { s0: 1, s1: 7, h0: 1, h1: 1, life: 2.2, spin: -2, hold: true });
  for (let i = 0; i < 5; i++) {
    after(i * STRIKE_GAP, () => {
      const bx = x + rnd(5), bz = z + rnd(5), gy = fx.groundAt(bx, bz);
      lightning(bx + rnd(3), gy + 30, bz + rnd(3), bx, gy, bz, COLORS.red, 0.5, 0.3);
      fx.flip.play('zap', bx, gy + 0.3, bz, COLORS.red, 3, { life: 0.45, flat: true });
      fx.decals.add('crack', bx, gy, bz, 2.5, [0.12, 0.02, 0.02], 8, 0.8);
      fx.lights.flash(bx, gy + 3, bz, [1, 0.35, 0.2], 40, 0.3, 25);
      addShake(0.25);
    });
  }
}

export function bossSlam(x, y, z) {
  dustColumn(x, y, z, 3.5);
  fx.mesh.spawn('crown', x, y, z, COLORS.orange, { s0: 1.5, s1: 7, h0: 3, h1: 4, life: 0.5 });
  fx.mesh.spawn('dome', x, y, z, [1.4, 0.5, 0.15], { s0: 1, s1: 4.4, h0: 1, h1: 1.8, life: 0.3, alpha: 0.55 });
  for (let i = 0; i < n(14); i++) fx.debris.rock.emit(x + rnd(2), y + 0.4, z + rnd(2), rnd(9), 6 + Math.random() * 7, rnd(9), 1.4, 0.2 + Math.random() * 0.25, [0.5, 0.42, 0.36]);
  fx.rings.ring(x, y, z, 7, COLORS.orange, 0.5);
  fx.decals.add('crack', x, y, z, 4, [0.1, 0.08, 0.06], 6, 0.8);
  fx.post?.chroma(0.03);
  fx.post?.punch(0.04);
  kickFov(4.5);
  addShake(0.6);
}
