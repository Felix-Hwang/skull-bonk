import { fx } from '../fx/index.js';
import { shockSpark, spawnPuff } from '../fx/presets.js';
import { BEHAVIORS } from './behaviors.js';
import { createEnemyRender } from './render.js';
import { ELITE, ELITE_CHANCE, pickType, SPEED_GROWTH, SPEED_RAMP, TYPES } from './types.js';
import { sfx } from '../audio/sfx.js';

export const EMAX = 3000;
const CELL = 2, DIE_TIME = 0.12, RISE_TIME = 0.3;
const FLOATS = ['x', 'z', 'y', 'yoff', 'hp', 'maxHp', 'spd', 'scale', 'flash', 'phase', 'atk', 'kx', 'kz',
  'st', 'sv', 'dieT', 'rise', 'freeze', 'slow', 'shock'];
const BYTES = ['type', 'mode', 'elite', 'revived', 'dying', 'tag', 'grp'];
export const TAG_TREASURE = 1, TAG_CHALLENGE = 2;
const TREASURE_LIFE = 10;

// Enemies per second: a gentle first minute, then quadratic growth toward ~25/s at 10:00.
const spawnRate = t => 1 + t * 0.02 + (t / 100) ** 2 * 0.35;

export function createEnemies(vats, scene, map) {
  const half = map.meta.half, GW = Math.ceil(half * 2 / CELL);
  const E = { count: 0, cap: 1000 };
  for (const f of FLOATS) E[f] = new Float32Array(EMAX);
  for (const f of BYTES) E[f] = new Uint8Array(EMAX);
  const all = [...FLOATS, ...BYTES].map(f => E[f]);
  const cellHead = new Int32Array(GW * GW), nextIdx = new Int32Array(EMAX);
  const render = createEnemyRender(vats, scene, EMAX);
  const clouds = [];
  const move = { x: 0, z: 0 }, pos = { x: 0, z: 0 };
  const tickCtx = { dt: 0, S: null, d: 0, dx: 0, dz: 0, speed: 0, hurtPlayer: null, shots: null };
  let puffBudget = 0;

  const cellOf = (px, pz) => {
    const i = Math.min(GW - 1, Math.max(0, Math.floor((px + half) / CELL)));
    const j = Math.min(GW - 1, Math.max(0, Math.floor((pz + half) / CELL)));
    return j * GW + i;
  };

  E.clear = () => { E.count = 0; clouds.length = 0; };

  // A point off-screen around the player, preferring ground at about the player's height
  // so plateaus and pits get their share of enemies.
  const ringPoint = S => {
    const lim = map.meta.playableBounds - 2;
    let best = null, bestDy = Infinity;
    for (let i = 0; i < 6; i++) {
      const a = Math.random() * 6.283, r = 38 + Math.random() * 10;
      const x = Math.max(-lim, Math.min(lim, S.x + Math.cos(a) * r)), z = Math.max(-lim, Math.min(lim, S.z + Math.sin(a) * r));
      const dy = Math.abs(map.groundAt(x, z) - S.y);
      if (dy < bestDy) { best = [x, z]; bestDy = dy; }
      if (dy < 3) break;
    }
    return best;
  };

  // Spawns one enemy of type tp (random by time when undefined) at a point or on a ring around the player.
  E.spawn = (S, atx, atz, tp, elite) => {
    if (E.count >= EMAX) return -1;
    const k = E.count++;
    let px = atx, pz = atz;
    if (px === undefined) [px, pz] = ringPoint(S);
    const lim = map.meta.playableBounds - 2;
    E.x[k] = Math.max(-lim, Math.min(lim, px)); E.z[k] = Math.max(-lim, Math.min(lim, pz));
    const type = tp ?? pickType(S.t, S.region), T = TYPES[type];
    const isElite = elite ?? Math.random() < ELITE_CHANCE;
    E.type[k] = type; E.elite[k] = isElite ? 1 : 0;
    E.maxHp[k] = E.hp[k] = T.hp * (1 + S.t / 240) * (isElite ? ELITE.hp : 1);
    E.spd[k] = T.spd * (0.92 + Math.random() * 0.16) * (1 + SPEED_GROWTH * Math.min(1, S.t / SPEED_RAMP));
    E.scale[k] = T.scale * (0.92 + Math.random() * 0.16) * (isElite ? ELITE.scale : 1);
    for (const f of ['flash', 'kx', 'kz', 'st', 'sv', 'freeze', 'slow', 'shock', 'yoff']) E[f][k] = 0;
    E.mode[k] = 0; E.revived[k] = 0; E.dying[k] = 0; E.tag[k] = 0; E.grp[k] = 0; E.atk[k] = -1;
    E.phase[k] = Math.random() * 2; E.rise[k] = 1;
    E.y[k] = map.groundAt(E.x[k], E.z[k]);
    if (puffBudget-- > 0) spawnPuff(E.x[k], E.y[k], E.z[k], T.flying);
    return k;
  };

  E.spawnTick = (dt, S) => {
    puffBudget = 4;
    S.spawnAcc += spawnRate(S.t) * (S.endless ? 2 : 1) * dt;
    while (S.spawnAcc >= 1) {
      S.spawnAcc--;
      if (E.count >= E.cap) continue;
      const type = pickType(S.t, S.region), T = TYPES[type];
      const k = E.spawn(S, undefined, undefined, type);
      if (T.horde && k >= 0) {
        const extra = T.horde[0] + Math.floor(Math.random() * (T.horde[1] - T.horde[0]));
        for (let i = 1; i < extra && E.count < E.cap; i++) E.spawn(S, E.x[k] + (Math.random() - 0.5) * 5, E.z[k] + (Math.random() - 0.5) * 5, type, false);
      }
    }
  };

  // A closed circle of weakened enemies around (cx, cz): cuts off the escape routes without being a wall of health.
  E.spawnRing = (S, cx, cz, count, radius, type, hpScale) => {
    for (let i = 0; i < count && E.count < E.cap; i++) {
      const a = i / count * Math.PI * 2;
      const k = E.spawn(S, cx + Math.cos(a) * radius, cz + Math.sin(a) * radius, type, false);
      if (k >= 0) E.hp[k] = E.maxHp[k] = E.maxHp[k] * hpScale;
    }
  };

  E.buildGrid = () => {
    cellHead.fill(-1);
    for (let k = 0; k < E.count; k++) {
      if (E.dying[k]) continue;
      const c = cellOf(E.x[k], E.z[k]); nextIdx[k] = cellHead[c]; cellHead[c] = k;
    }
  };

  // Calls fn(k) for enemies in cells overlapping the circle; stop early by returning true.
  E.forNear = (px, pz, r, fn) => {
    const i0 = Math.max(0, Math.floor((px - r + half) / CELL)), i1 = Math.min(GW - 1, Math.floor((px + r + half) / CELL));
    const j0 = Math.max(0, Math.floor((pz - r + half) / CELL)), j1 = Math.min(GW - 1, Math.floor((pz + r + half) / CELL));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++)
      for (let k = cellHead[j * GW + i]; k !== -1; k = nextIdx[k]) if (fn(k) === true) return;
  };

  // Applies damage and a knockback impulse; returns true when this hit killed the enemy.
  E.hit = (k, dmg, ix = 0, iz = 0) => {
    if (E.hp[k] <= 0) return false;
    E.hp[k] -= dmg;
    E.flash[k] = 0.09;
    const m = TYPES[E.type[k]].mass * (E.elite[k] ? 2 : 1);
    E.kx[k] += ix / m; E.kz[k] += iz / m;
    return E.hp[k] <= 0;
  };

  E.update = (dt, S, hurtPlayer, shots) => {
    E.buildGrid();
    const c = tickCtx;
    c.dt = dt; c.S = S; c.hurtPlayer = hurtPlayer; c.shots = shots;
    for (let k = 0; k < E.count; k++) {
      if (E.dying[k]) { E.dieT[k] -= dt; continue; }
      updateOne(k, c);
    }
    updateClouds(dt, S, hurtPlayer);
  };

  function updateOne(k, c) {
    const { dt, S } = c, T = TYPES[E.type[k]];
    if (E.flash[k] > 0) E.flash[k] -= dt;
    if (E.rise[k] > 0) { E.rise[k] = Math.max(0, E.rise[k] - dt / RISE_TIME); return; }
    if (T.regen) E.hp[k] = Math.min(E.maxHp[k], E.hp[k] + E.maxHp[k] * T.regen * dt);
    if (E.shock[k] > 0) { E.shock[k] -= dt; if (Math.random() < 0.3) shockSpark(E.x[k], E.y[k], E.z[k]); }
    if (E.slow[k] > 0) E.slow[k] -= dt;
    c.dx = S.x - E.x[k]; c.dz = S.z - E.z[k]; c.d = Math.hypot(c.dx, c.dz) || 1;
    c.speed = E.spd[k] * (E.slow[k] > 0 ? 0.8 : 1) * (E.atk[k] >= 0 ? 0.35 : 1);
    if (!T.flying && map.waterAt(E.x[k], E.z[k]) !== null) c.speed *= 0.7;
    if (E.freeze[k] > 0) { E.freeze[k] -= dt; move.x = move.z = 0; }
    else if (E.tag[k] === TAG_TREASURE) flee(k, c);
    else {
      if (E.atk[k] >= 0 && S.t - E.atk[k] > render.attackTime[E.type[k]]) E.atk[k] = -1;
      if (E.atk[k] < 0 && c.d < 1.6 * E.scale[k] + 0.4) E.atk[k] = S.t;
      BEHAVIORS[(E.elite[k] && T.eliteBehavior) || T.behavior](E, k, T, c, move);
    }
    if (E.shock[k] > 0) { move.x *= 0.2; move.z *= 0.2; }
    separate(k);
    const decay = Math.exp(-7 * dt);
    pos.x = E.x[k] + (move.x + E.kx[k]) * dt; pos.z = E.z[k] + (move.z + E.kz[k]) * dt;
    E.kx[k] *= decay; E.kz[k] *= decay;
    if (!T.flying) map.pushOut(pos, 0.35 * E.scale[k], E.y[k]);
    else { const lim = map.meta.playableBounds; pos.x = Math.max(-lim, Math.min(lim, pos.x)); pos.z = Math.max(-lim, Math.min(lim, pos.z)); }
    E.x[k] = pos.x; E.z[k] = pos.z;
    E.y[k] = map.groundAt(E.x[k], E.z[k]) + E.yoff[k];
    if (E.freeze[k] <= 0 && c.d < 0.9 * E.scale[k] + 0.3 && Math.abs(E.y[k] - S.y) < 1.6)
      c.hurtPlayer(T.dmg * (E.elite[k] ? 1.5 : 1), k);
  }

  // Treasure goblin: runs away, sparkles, vanishes when its time is up.
  function flee(k, c) {
    move.x = -c.dx / c.d * E.spd[k]; move.z = -c.dz / c.d * E.spd[k];
    if (Math.random() < 0.5) fx.glow.emit(E.x[k], E.y[k] + 1, E.z[k], 0, 1, 0, 0.6, 0.4, 0, [2.2, 1.6, 0.4]);
    if ((E.sv[k] += c.dt) > TREASURE_LIFE) { E.dying[k] = 1; E.dieT[k] = DIE_TIME; spawnPuff(E.x[k], E.y[k], E.z[k], true); sfx('treasure_flee', { x: E.x[k], z: E.z[k] }); }
  }

  E.spawnTreasure = S => {
    const k = E.spawn(S, S.x + (Math.random() - 0.5) * 30, S.z + (Math.random() - 0.5) * 30, 2, true);
    if (k < 0) return;
    E.tag[k] = TAG_TREASURE; E.spd[k] = 6.2; E.maxHp[k] = E.hp[k] = 60 * (1 + S.t / 240);
  };

  function separate(k) {
    const nb = nextIdx[k];
    if (nb === -1) return;
    const sx = E.x[k] - E.x[nb], sz = E.z[k] - E.z[nb], sd = sx * sx + sz * sz;
    if (sd < 0.5 && sd > 0.0001) { move.x += sx / sd * 0.6; move.z += sz / sd * 0.6; }
  }

  E.addCloud = (x, z) => { clouds.push({ x, z, t: 1.5 }); };

  function updateClouds(dt, S, hurtPlayer) {
    for (let i = clouds.length - 1; i >= 0; i--) {
      const cl = clouds[i];
      if ((cl.t -= dt) <= 0) { clouds.splice(i, 1); continue; }
      const y = map.groundAt(cl.x, cl.z);
      if (Math.random() < dt * 25) fx.smoke.emit(cl.x + (Math.random() - 0.5) * 2.4, y + 0.4, cl.z + (Math.random() - 0.5) * 2.4,
        0, 0.6, 0, 0.9, 1, 2, [0.55, 0.85, 0.3], { alpha: 0.5 });
      if (Math.hypot(S.x - cl.x, S.z - cl.z) < 1.8 && S.y - y < 1.5) hurtPlayer(4, -1, 'spores');
    }
  }

  const copy = (to, from) => { for (const a of all) a[to] = a[from]; };

  // Starts the death pop for enemies at 0 hp (onDeath(k) once; revivers may stand back up), removes finished ones.
  E.reap = (onDeath, onRevive) => {
    for (let k = 0; k < E.count; k++) {
      if (E.dying[k]) {
        if (E.dieT[k] <= 0) { copy(k, --E.count); k--; }
        continue;
      }
      if (E.hp[k] > 0) continue;
      const T = TYPES[E.type[k]];
      if (E.tag[k] === 0 && T.revive && !E.revived[k] && Math.random() < T.revive) {
        E.revived[k] = 1; E.hp[k] = E.maxHp[k] * 0.5; E.rise[k] = 1; E.kx[k] = E.kz[k] = 0;
        onRevive(k);
        continue;
      }
      E.dying[k] = 1; E.dieT[k] = DIE_TIME;
      onDeath(k);
    }
  };

  E.sync = (time, S, camera) => render.sync(E, time, S, camera);

  return E;
}
