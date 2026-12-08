import * as THREE from 'three';
import { findClip } from './anim.js';
import { fx } from './fx/index.js';
import { settings } from './settings.js';
import { bossArrive, bossSlam } from './fx/eventfx.js';
import { sfx } from './audio/sfx.js';

const SCALE = 0.8, FINAL_SCALE = 1.12;
const ROAR_TIME = 1.6, ATTACK_TIME = 1.15, SLAM_AT = 0.58, DEATH_LINGER = 2.6, SLAM_R = 3.8, SUMMON_EVERY = 8;
const FLASH = new THREE.Color(0xffffff), RAGE = new THREE.Color(0xff2a10);
const RECOVER_TIME = 0.7, HIT_WEIGHT = 0.6, HIT_EVERY = 1.1;
// Rapid hits must not strobe a model this large (photosensitivity).
const FLASH_TIME = 0.08, FLASH_EVERY = 0.4;

function bossMaterials(root) {
  const mats = new Set();
  root.traverse(o => { if (o.isMesh) mats.add(o.material); });
  return [...mats].map(m => ({ m, emissive: m.emissive.clone(), intensity: m.emissiveIntensity }));
}

// Goblin king. The final boss is the same model, bigger and enraged: triple slams and summoned minions.
export function createBoss(gltf, scene) {
  const root = gltf.scene;
  root.visible = false;
  scene.add(root);
  const mixer = new THREE.AnimationMixer(root);
  const actions = {};
  for (const name of ['Walk', 'Idle', 'Attack', 'Roar', 'Death', 'Hit']) {
    const a = mixer.clipAction(findClip(gltf, name));
    if (name !== 'Walk' && name !== 'Idle') { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = name !== 'Hit'; }
    actions[name] = a;
  }
  const mats = bossMaterials(root);
  let current = null, hitW = 0, hitCool = 0, flashCool = 0;

  const B = { on: false, x: 0, z: 0, y: 0, hp: 0, max: 0, n: 0, flash: 0, state: 'gone', t: 0, slammed: false,
    final: false, slams: 0, summonT: 0, onSummon: null };

  const play = name => {
    const a = actions[name];
    a.reset().play();
    if (current && current !== a) current.crossFadeTo(a, 0.15, false);
    current = a;
  };
  const enter = state => { B.state = state; B.t = 0; };

  // A partial-weight flinch layered over walking or idling, at most every HIT_EVERY seconds.
  const flinch = () => {
    if (hitCool > 0 || (B.state !== 'walk' && B.state !== 'recover')) return;
    actions.Hit.reset().play();
    hitW = HIT_WEIGHT; hitCool = HIT_EVERY;
  };
  const fadeHit = dt => {
    hitCool -= dt;
    hitW = Math.max(0, hitW - dt * 0.9);
    actions.Hit.setEffectiveWeight(hitW);
  };
  const scale = () => (B.final ? FINAL_SCALE : SCALE);

  B.clear = () => { B.on = false; B.n = 0; B.final = false; enter('gone'); root.visible = false; };

  B.spawn = (S, lim, final = false) => {
    B.n++;
    B.on = true;
    B.final = final;
    B.max = B.hp = 900 * B.n * (1 + S.t / 240) * (final ? 3 : 1);
    const a = Math.random() * 6.283;
    B.x = Math.max(-lim, Math.min(lim, S.x + Math.cos(a) * 22));
    B.z = Math.max(-lim, Math.min(lim, S.z + Math.sin(a) * 22));
    root.scale.setScalar(scale());
    root.visible = true;
    B.summonT = SUMMON_EVERY;
    enter('roar');
    play('Roar');
    bossArrive(B.x, fx.groundAt(B.x, B.z), B.z);
    sfx('boss_arrive');
  };

  B.damage = dmg => {
    if (!B.on) return;
    B.hp -= dmg;
    if (flashCool <= 0) { B.flash = FLASH_TIME; flashCool = FLASH_EVERY; }
    flinch();
  };

  B.kill = () => { B.on = false; enter('dying'); play('Death'); };

  const startAttack = () => {
    enter('attack'); B.slammed = false; play('Attack');
    sfx('boss_windup', { x: B.x, z: B.z });
    fx.rings.telegraph(B.x, B.y, B.z, SLAM_R * scale() / SCALE, [1, 0.2, 0.15], SLAM_AT);
  };

  B.update = (dt, S, groundAt, hurtPlayer) => {
    if (B.state === 'gone') return;
    B.t += dt;
    const dx = S.x - B.x, dz = S.z - B.z, d = Math.hypot(dx, dz) || 1, reach = scale() / SCALE;
    if (B.state === 'dying') {
      if (B.t > DEATH_LINGER) { enter('gone'); root.visible = false; }
      return;
    }
    if (B.final && (B.summonT -= dt) <= 0) { B.summonT = SUMMON_EVERY; B.onSummon?.(B.x, B.z); }
    if (B.state === 'roar' && B.t > ROAR_TIME) { enter('walk'); play('Walk'); }
    if (B.state === 'walk') {
      const speed = B.final ? 3.4 : 2.6;
      if (d > 2.4 * reach) { B.x += dx / d * speed * dt; B.z += dz / d * speed * dt; }
      if (d < 3.4 * reach) { B.slams = B.final ? 3 : 1; startAttack(); }
    }
    if (B.state === 'attack') {
      if (!B.slammed && B.t > SLAM_AT) {
        B.slammed = true;
        bossSlam(B.x, B.y, B.z);
        sfx('boss_slam', { x: B.x, z: B.z });
        if (d < SLAM_R * reach && Math.abs(B.y - S.y) < 3) hurtPlayer(B.final ? 28 : 22, B.x, B.z);
      }
      if (B.t > ATTACK_TIME) {
        if (--B.slams > 0) startAttack(); else { enter('recover'); play('Idle'); }
      }
    }
    if (B.state === 'recover' && B.t > RECOVER_TIME * (B.final ? 0.5 : 1)) { enter('walk'); play('Walk'); }
    if (d < 1.8 * reach && Math.abs(B.y - S.y) < 3) hurtPlayer(10, B.x, B.z);
    B.y = groundAt(B.x, B.z);
    B.flash = Math.max(0, B.flash - dt);
    flashCool -= dt;
  };

  B.sync = (dt, S) => {
    if (!root.visible) return;
    root.position.set(B.x, B.y, B.z);
    if (B.state !== 'dying') root.rotation.y = Math.atan2(S.x - B.x, S.z - B.z);
    for (const { m, emissive, intensity } of mats) {
      if (B.flash > 0) { m.emissive.copy(FLASH); m.emissiveIntensity = settings.calm ? 0.12 : 0.35; }
      else if (B.final) { m.emissive.copy(RAGE); m.emissiveIntensity = 0.25 + 0.1 * Math.sin(S.t * 6); }
      else { m.emissive.copy(emissive); m.emissiveIntensity = intensity; }
    }
    fadeHit(dt);
    mixer.update(dt);
  };

  return B;
}
