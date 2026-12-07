import { offCooldown, takeBudget } from './budget.js';
import { fanBurst, rnd, sphereBurst, TAU } from './emit.js';
import { fx, n } from './index.js';
import { COLORS } from './presets.js';
import { F_TWINKLE } from './sprites.js';

const CORE = [1.5, 1.5, 1.6];
const IVORY = [1.35, 1.1, 0.55], BONE_GOLD = [1.5, 0.85, 0.1];
const WIND = [0.35, 1.15, 1.25], WIND_EVO = [0.7, 0.6, 1.5];
const SOUL_EVO = [0.8, 0.7, 1.6];
const ICE = [0.65, 1.25, 1.6];

// Bone: ivory slash arcs and flying bone chips; evolved, a golden compass of blades.
export function boneLaunch(x, y, z, angle, evo) {
  const color = evo ? BONE_GOLD : IVORY;
  fx.mesh.spawn('crescent', x, y, z, color, { yaw: angle, s0: 1.1, s1: 2.7, h0: 1.5, h1: 2.5, life: 0.24, alpha: 1 });
  fanBurst(fx.glow, x, y, z, angle, 0.5, n(4), 9, 0.2, 0.28, color, { drag: 4 });
  if (!evo) return;
  fx.mesh.spawn('rays', x, y - 1.1, z, BONE_GOLD, { yaw: angle, s0: 1, s1: 3.4, h0: 1, h1: 1, life: 0.3, spin: 2, alpha: 0.7 });
}

export function boneChips(x, y, z, vx, vz) {
  if (!takeBudget('chips', 5)) return;
  for (let i = 0; i < n(3); i++) fx.debris.bone.emit(x, y, z, vx * 0.15 + rnd(3), 3 + Math.random() * 3, vz * 0.15 + rnd(3), 0.8, 0.16, COLORS.bone);
  if (takeBudget('boneFlare', 2)) fx.flip.play('flare', x, y, z, IVORY, 1.3, { life: 0.26, alpha: 0.85 });
}

// Orbs: skulls wrapped in soul flame, bursting into small ghost light on contact.
export function orbHalo(x, y, z, time, i, size, evo) {
  const color = evo ? SOUL_EVO : COLORS.green;
  fx.mesh.draw('swirl', x, y - 0.55 * size, z, color, 0.8 * size, 1.25 * size, time * 7 + i * 2, 0.95);
}

export function shieldHalo(x, y, z, time) {
  fx.mesh.draw('dome', x, y, z, [0.45, 0.9, 1.6], 1.35, 2.3, time * 0.8, 0.3);
}

export function orbSpark(x, y, z, color) {
  if (!takeBudget('orb', 6)) return;
  sphereBurst(fx.glow, x, y, z, n(3), 5, 0.2, 0.3, color, { drag: 4 });
  if (takeBudget('orbFlare', 2)) fx.flip.play('puff', x, y, z, color, 0.9, { life: 0.3, rise: 1.5 });
}

// Boomerang: a spinning wind vortex that rides with the blade; evolved, a wide suction funnel.
export function boomerangWind(x, y, z, time, i, size, evo) {
  fx.mesh.draw('swirl', x, y - 0.25, z, evo ? WIND_EVO : WIND, 1.25 * size, 0.55 * size, -time * 16 - i, 0.85);
  if (!evo) return;
  fx.mesh.draw('swirl', x, y - 0.9, z, WIND, 3.1, 1.4, -time * 6 - i, 0.28);
}

export function boomerangGlint(x, y, z, color) {
  fx.glow.emit(x + rnd(0.3), y + rnd(0.2), z + rnd(0.3), 0, 0.3, 0, 0.22, 0.45, 0, color, { flags: F_TWINKLE });
}

export function boomerangCatch(x, y, z, color) {
  sphereBurst(fx.glow, x, y, z, n(6), 6, 0.3, 0.3, color, { drag: 4 });
  fx.mesh.spawn('crescent', x, y, z, WIND, { yaw: Math.random() * TAU, s0: 0.5, s1: 1.7, h0: 1, h1: 1, life: 0.2, spin: 8 });
}

// Lightning: crackling Blender arcs at every strike and a branded ground ring; evolved, ice spikes.
export function lightningCast(x, y, z, color) {
  fx.flip.play('zap', x, y, z, color, 1.3, { life: 0.28, alpha: 0.8 });
}

function iceSpikes(x, y, z) {
  for (let i = 0; i < 4; i++) {
    const a = i / 4 * TAU + rnd(0.5);
    fx.mesh.spawn('shard', x + Math.sin(a) * 0.5, y, z + Math.cos(a) * 0.5, ICE,
      { yaw: a, tilt: 0.45, s0: 0.5, s1: 0.8, h0: 0.2, h1: 1.5, life: 0.55, hold: true });
  }
}

export function lightningStrike(x, y, z, color, evo) {
  if (!takeBudget('strike', 5)) return;
  const gy = fx.groundAt(x, z);
  fx.decals.add('scorch', x, gy, z, 0.9, [0.1, 0.08, 0.14], 2.5, 0.55);
  fx.flip.play('zap', x, y, z, color, 1.7, { life: 0.3 });
  fx.flip.play('zap', x, gy + 0.15, z, color, 1.9, { life: 0.4, flat: true, alpha: 0.75 });
  for (let i = 0; i < n(4); i++) fx.glow.emit(x + rnd(0.3), gy + 0.2, z + rnd(0.3), rnd(2), 4 + Math.random() * 3, rnd(2), 0.3, 0.25, 0, color, { grav: 10 });
  if (evo && takeBudget('ice', 3)) iceSpikes(x, gy, z);
}

// Lance: a spirit spear with a spiral wake.
export function lanceBlade(x, y, z, angle, time, size) {
  fx.mesh.draw('spear', x, y, z, [0.4, 0.95, 1.6], 1.35 * size, 1.35 * size, angle, 0.95);
  fx.mesh.draw('swirl', x, y, z, [0.55, 0.8, 1.6], 0.55 * size, 1.9, angle, 0.6, -Math.PI / 2);
  if (Math.random() < 0.3) fx.glow.emit(x + rnd(0.3), y + rnd(0.3), z + rnd(0.3), 0, 0.5, 0, 0.35, 0.28, 0, CORE);
}

export function lanceLaunch(x, y, z, angle, color) {
  fanBurst(fx.glow, x, y, z, angle, 0.35, n(6), 14, 0.25, 0.35, color, { drag: 4 });
  if (!offCooldown('lanceMuzzle', 80)) return;
  fx.flip.play('flare', x, y, z, color, 1.5, { life: 0.25 });
  fx.mesh.spawn('crown', x, y, z, color, { yaw: angle, tilt: Math.PI / 2, s0: 0.3, s1: 1.4, h0: 0.8, h1: 0.8, life: 0.25 });
}

export function lanceEnd(x, y, z, color) {
  sphereBurst(fx.glow, x, y, z, n(8), 7, 0.4, 0.35, color, { drag: 3, flags: F_TWINKLE });
  fx.flip.play('flare', x, y, z, color, 1.4, { life: 0.3, alpha: 0.75 });
}
