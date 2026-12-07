import { takeBudget } from './budget.js';
import { elasticOut } from './ease.js';
import { flatBurst, rnd, sphereBurst, TAU } from './emit.js';
import { fx, n } from './index.js';
import { COLORS, dust } from './presets.js';
import { kickFov } from './punch.js';
import { addShake } from './shake.js';
import { F_TWINKLE } from './sprites.js';

const BONE_WARM = [1.1, 0.9, 0.6];
const DIRT = [0.45, 0.33, 0.22], ROCK = [0.55, 0.47, 0.4];
const EARTH = [1.45, 0.7, 0.12];
const VIOLET = [0.85, 0.3, 1.45], VIOLET_SOFT = [0.55, 0.25, 1.2];
const BOMB = [1.4, 0.55, 0.12];

function dustSkirt(x, y, z, r) {
  for (let i = 0; i < n(14); i++) {
    const a = i / 14 * TAU + rnd(0.2);
    fx.smoke.emit(x + Math.cos(a) * 0.8, y + 0.2, z + Math.sin(a) * 0.8, Math.cos(a) * r * 2.4, 0.6, Math.sin(a) * r * 2.4, 0.5, 0.7, 1.9, [0.6, 0.52, 0.42], { alpha: 0.5, drag: 4 });
  }
}

function evoShockwave(x, y, z, r) {
  fx.mesh.spawn('dome', x, y, z, COLORS.gold, { s0: 1, s1: r, h0: 0.8, h1: r * 0.4, life: 0.42, alpha: 0.6 });
  fx.mesh.spawn('rays', x, y + 0.2, z, COLORS.gold, { s0: 1.5, s1: r * 1.2, h0: 1, h1: 1, life: 0.5, spin: 1.5, alpha: 0.75 });
  fx.mesh.spawn('crown', x, y, z, COLORS.gold, { yaw: 0.14, s0: 1, s1: r * 1.15, h0: 2.6, h1: 3.2, life: 0.5, delay: 0.12 });
  for (let i = 0; i < n(16); i++) {
    const a = Math.random() * TAU, d = r * (0.3 + Math.random() * 0.7);
    fx.glow.emit(x + Math.cos(a) * d, y + 0.3, z + Math.sin(a) * d, 0, 4 + Math.random() * 5, 0, 0.7, 0.4, 0, COLORS.gold, { drag: 1.5, flags: F_TWINKLE });
  }
  fx.decals.add('crack', x, y, z, r * 0.8, [0.35, 0.22, 0.05], 5, 0.7);
}

// Shockwave: a crown of earth spikes racing outwards with rocks thrown up.
export function shockwave(x, y, z, r, evo) {
  const color = evo ? COLORS.gold : EARTH;
  fx.mesh.spawn('crown', x, y, z, color, { s0: 0.8, s1: r, h0: 1.2, h1: 2.4, life: 0.4 });
  fx.mesh.spawn('crown', x, y, z, [1.1, 0.95, 0.7], { yaw: 0.14, s0: 0.5, s1: r * 0.65, h0: 1, h1: 1.4, life: 0.42, delay: 0.07, alpha: 0.7 });
  fx.rings.ring(x, y, z, r, color, 0.35);
  fx.decals.add('crack', x, y, z, r * 0.55, [0.1, 0.08, 0.06], 4, 0.6);
  dustSkirt(x, y, z, r);
  for (let i = 0; i < n(12); i++) {
    const a = Math.random() * TAU, v = r * (0.7 + Math.random());
    fx.debris.rock.emit(x + Math.cos(a), y + 0.3, z + Math.sin(a), Math.cos(a) * v, 4 + Math.random() * 5, Math.sin(a) * v, 1, 0.15 + Math.random() * 0.14, ROCK);
  }
  fx.lights.flash(x, y + 1.5, z, [1, 0.85, 0.6], 35, 0.25, r * 3);
  if (evo) evoShockwave(x, y, z, r);
  kickFov(1 + r * 0.25);
  addShake(0.06 + r * 0.012);
}

// Aura: two counter-turning Blender sigils with wisps drifting up out of them.
export function auraSigil(x, y, z, r, time, pulse) {
  fx.mesh.draw('sigil', x, y, z, VIOLET, r * (1 + pulse * 0.06), 1, time * 0.7, 0.6 + pulse * 0.3);
  fx.mesh.draw('sigil', x, y + 0.05, z, VIOLET_SOFT, r * 0.55, 1, -time * 1.6, 0.4 + pulse * 0.2);
}

export function auraMote(x, y, z) {
  fx.glow.emit(x, y, z, 0, 1.5 + Math.random(), 0, 0.9, 0.32, 0, VIOLET);
}

export function auraPulse(x, y, z, r) {
  fx.mesh.spawn('crown', x, y - 0.1, z, VIOLET, { yaw: Math.random(), s0: r * 0.55, s1: r, h0: 0.6, h1: 1.1, life: 0.34, alpha: 0.5 });
}

export function spikeWarn(x, y, z, life) {
  fx.mesh.spawn('sigil', x, y + 0.12, z, EARTH, { s0: 1.4, s1: 0.8, h0: 1, h1: 1, life: life + 0.1, spin: 5, hold: true });
}

// Spikes: bone fangs tearing out of the ground.
export function spikeErupt(x, y, z) {
  dust(x, y, z, 5, 0.8);
  sphereBurst(fx.glow, x, y + 0.6, z, n(5), 5, 0.25, 0.3, BONE_WARM, { drag: 4, up: 3 });
  if (takeBudget('spikeRays', 4)) {
    fx.mesh.spawn('rays', x, y + 0.15, z, BONE_WARM, { yaw: Math.random() * TAU, s0: 0.6, s1: 2.4, h0: 1, h1: 1, life: 0.3 });
    fx.mesh.spawn('column', x, y, z, EARTH, { s0: 0.9, s1: 1.2, h0: 1.5, h1: 3.2, life: 0.35, alpha: 0.65 });
  }
  for (let i = 0; i < n(5); i++) fx.debris.rock.emit(x, y + 0.3, z, rnd(3), 5 + Math.random() * 5, rnd(3), 1, 0.15, DIRT);
}

export function bombMarker(x, y, z, radius, life) {
  fx.mesh.spawn('sigil', x, y + 0.15, z, BOMB, { s0: radius * 1.35, s1: radius * 0.75, h0: 1, h1: 1, life, spin: 3.5, alpha: 0.75, hold: true });
}

export function bombFuse(x, y, z) {
  fx.glow.emit(x, y + 0.5, z, rnd(1.5), 1 + Math.random() * 2, rnd(1.5), 0.3, 0.3, 0, [1.5, 1, 0.35], { flags: F_TWINKLE, drag: 2 });
  fx.smoke.emit(x, y, z, 0, 0.4, 0, 0.6, 0.35, 0.9, [0.3, 0.28, 0.28], { alpha: 0.55 });
}

// Evolved bombs split into golden children that pop as small starbursts.
export function bombCluster(x, y, z, radius) {
  fx.mesh.spawn('rays', x, y + 0.3, z, COLORS.gold, { yaw: Math.random() * TAU, s0: radius * 0.4, s1: radius * 1.2, h0: 1, h1: 1, life: 0.35, spin: 3 });
  flatBurst(fx.glow, x, y + 0.4, z, n(8), radius * 4, 0.3, 0.3, COLORS.gold, { drag: 4 });
}

export const spikeRise = p => Math.max(0.01, elasticOut(Math.min(1, p)));
