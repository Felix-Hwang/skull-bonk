import { critBurst, frostBurst, hitSpark } from './fx/presets.js';
import { hitstop } from './fx/time.js';
import { dmgNum } from './dmgnums.js';
import { logHit } from './runlog.js';
import { S, U } from './state.js';
import { sfx } from './audio/sfx.js';

const KNOCK = 7;
const HIT_SOUNDS = { lightning: 'hit_zap', lance: 'hit_spirit', orbs: 'hit_soft', aura: 'hit_soft', thorns: 'hit_soft' };
let stopCooldown = 0;

// Damage dealt per weapon id this run, for the results screen.
export const damageBySource = {};

export function resetCombat() {
  for (const k of Object.keys(damageBySource)) delete damageBySource[k];
}

export function tickCombat(dt) { stopCooldown -= dt; }

function roll(base) {
  const crit = Math.random() < U.crit;
  return { dmg: base * U.might * (crit ? U.critDmg : 1), crit };
}

function track(src, dmg, crit) {
  damageBySource[src] = (damageBySource[src] || 0) + dmg;
  logHit(dmg, src, crit);
}

function critFeedback(x, y, z) {
  critBurst(x, y, z);
  if (stopCooldown <= 0) { hitstop(0.03); stopCooldown = 0.15; }
}

// opts: { src, fx: [r,g,b] spark color, knock (multiplier), fromX/fromZ (knockback origin), noNumber }
export function hitEnemy(enemies, k, base, opts) {
  if (enemies.hp[k] <= 0) return false;
  const { dmg, crit } = roll(base);
  const x = enemies.x[k], z = enemies.z[k], y = enemies.y[k] + 1.1 * enemies.scale[k];
  const ox = opts.fromX ?? S.x, oz = opts.fromZ ?? S.z;
  const dx = x - ox, dz = z - oz, d = Math.hypot(dx, dz) || 1;
  const kb = KNOCK * (opts.knock ?? 1) * U.knock;
  const dead = enemies.hit(k, dmg, dx / d * kb, dz / d * kb);
  if (Math.random() < U.freezeChance) { enemies.freeze[k] = 1; frostBurst(x, enemies.y[k], z); sfx('freeze', { x, z }); }
  sfx(crit ? 'crit' : HIT_SOUNDS[opts.src] ?? 'hit', { x, z });
  if (!opts.noNumber || crit) dmgNum(x, y + 0.5, z, dmg, crit ? 'crit' : 'n');
  hitSpark(x, y, z, opts.fx, crit, dx / d, dz / d);
  if (crit) critFeedback(x, y, z);
  track(opts.src, dmg, crit);
  return dead;
}

export function hitBoss(boss, base, src, color) {
  if (!boss.on) return;
  const { dmg, crit } = roll(base);
  boss.damage(dmg);
  sfx(crit ? 'crit' : 'hit_boss', { x: boss.x, z: boss.z });
  const y = boss.y + 3.2;
  dmgNum(boss.x, y + 0.6, boss.z, dmg, crit ? 'crit' : 'boss', true);
  hitSpark(boss.x, y, boss.z, color, true);
  if (crit) critFeedback(boss.x, y, boss.z);
  track(src, dmg, crit);
}
