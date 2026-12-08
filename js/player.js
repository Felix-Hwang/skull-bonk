import * as THREE from 'three';
import { approach, findClip, splitClip } from './anim.js';
import { blockSteep } from './climb.js';
import { airJump, footstep, jumpPuff } from './fx/movefx.js';
import { landing, speedGhost, splash } from './fx/presets.js';
import { POSE_NAMES, poseSparkle, rollPose } from './poses.js';
import { settings } from './settings.js';
import { sfx } from './audio/sfx.js';

// glTF bone names lose their dots in three.js ("upperarm.L" -> "upperarmL").
const UPPER = new Set(['spine', 'chest', 'head', 'jaw', 'upperarmL', 'upperarmR', 'forearmL', 'forearmR', 'handL', 'handR']);
const LOCOMOTION = ['Idle', 'Run', 'Jump'];
const JUMP_VY = [11, 10, 9.5], WADE = 0.62, FAST_FROM = 8.4;
const LEAN = 0.16, TAKEOFF = 0.07, YAW_RATE = 22;

// Jump take-off: a quick crouch (-1) springing into a stretch (+1) that eases out.
const takeoff = t => (t < TAKEOFF ? -1 + 2 * t / TAKEOFF : Math.exp(-(t - TAKEOFF) * 6));

function createAnimator(gltf) {
  const mixer = new THREE.AnimationMixer(gltf.scene);
  const loco = {};
  for (const name of LOCOMOTION) {
    const { upper, lower } = splitClip(findClip(gltf, name), UPPER);
    loco[name] = { up: mixer.clipAction(upper), lo: mixer.clipAction(lower), w: name === 'Idle' ? 1 : 0 };
    loco[name].up.play();
    loco[name].lo.play();
  }
  const once = clip => { const a = mixer.clipAction(clip); a.setLoop(THREE.LoopOnce, 1); return a; };
  const overlays = { Throw: once(findClip(gltf, 'Throw')), Hit: once(splitClip(findClip(gltf, 'Hit'), UPPER).upper) };
  const poses = POSE_NAMES.map(name => { const a = once(findClip(gltf, name)); a.clampWhenFinished = true; return a; });
  let upperW = 1, overlay = null, overlayT = 0, pose = null, poseW = 0, poseOn = false;
  mixer.addEventListener('finished', e => { if (e.action === pose) poseOn = false; });

  return {
    startPose(i) {
      pose?.stop();
      pose = poses[i];
      pose.reset().play();
      poseOn = true;
    },
    endPose() { poseOn = false; },
    restart(name) {
      loco[name].up.reset();
      loco[name].lo.reset();
    },
    overlay(name, duration) {
      if (name === 'Hit') poseOn = false;
      const a = overlays[name];
      a.reset();
      a.timeScale = a.getClip().duration / duration;
      a.play();
      overlay = a;
      overlayT = duration;
    },
    update(dt, state) {
      overlayT -= dt;
      upperW = approach(upperW, overlayT > 0 ? 0 : 1, dt * 14);
      poseW = approach(poseW, poseOn ? 1 : 0, dt * (poseOn ? 12 : 9));
      const free = 1 - poseW;
      for (const name of LOCOMOTION) {
        const L = loco[name];
        L.w = approach(L.w, name === state ? 1 : 0, dt * 10);
        L.lo.setEffectiveWeight(L.w * free);
        L.up.setEffectiveWeight(L.w * upperW * free);
      }
      for (const a of Object.values(overlays)) a.setEffectiveWeight(a === overlay ? (1 - upperW) * free : 0);
      if (pose) {
        pose.setEffectiveWeight(poseW);
        if (!poseOn && poseW === 0) { pose.stop(); pose = null; }
      }
      mixer.update(dt);
    },
  };
}

export function createPlayer(gltf, scene) {
  const root = gltf.scene;
  scene.add(root);
  const anim = createAnimator(gltf);
  const shadow = new THREE.Mesh(new THREE.CircleGeometry(0.6, 10),
    new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.3, depthWrite: false }));
  shadow.rotation.x = -Math.PI / 2;
  scene.add(shadow);
  const pos = { x: 0, z: 0 };
  let moving = false, squash = 0, jumpT = 9, lean = 0, clock = 0, stepT = 0;
  let yaw = 0, aimYaw = 0, aimT = 0;
  root.rotation.order = 'YXZ';

  // Landing squash, take-off stretch, idle breathing and a forward lean while running.
  const bounce = (dt, S) => {
    clock += dt; jumpT += dt;
    squash = Math.max(0, squash - dt * 6);
    const breath = S.grounded && !moving ? Math.sin(clock * 3.2) * 0.025 : 0;
    const k = squash * 0.25 - takeoff(jumpT) * 0.2 - breath;
    root.scale.set(1 + k * 0.6, 1 - k, 1 + k * 0.6);
    lean = approach(lean, moving && S.grounded ? LEAN : 0, dt * 0.8);
    root.rotation.x = lean * Math.cos(yaw - S.face);
  };

  const turned = (from, to, k) => from + Math.atan2(Math.sin(to - from), Math.cos(to - from)) * k;

  // Visual only: S.face keeps the movement direction for the minimap and the weapons that fire forward.
  const updateYaw = (dt, face) => {
    aimT -= dt;
    yaw = turned(yaw, aimT > 0 ? aimYaw : face, 1 - Math.exp(-YAW_RATE * dt));
  };

  return {
    playOverlay: (name, duration) => anim.overlay(name, duration),

    jump(S, U) {
      if (S.paused) return;
      if (S.grounded) S.jumps = 0;
      if (S.jumps >= 2 + U.extraJumps) return;
      const air = !S.grounded;
      S.vy = JUMP_VY[Math.min(2, S.jumps++)];
      S.grounded = false;
      if (air) airJump(S.x, S.y, S.z); else jumpPuff(S.x, S.y, S.z);
      sfx(air ? 'jump_air' : 'jump');
      anim.restart('Jump');
      jumpT = 0;
      if (S.jumps >= 2) this.tryPose(S, rollPose());
    },

    tryPose(S, index) {
      if (index < 0) return;
      anim.startPose(index);
      poseSparkle(S.x, S.y, S.z);
      sfx('pose');
    },

    move(dt, S, U, [ix, iy], yaw, map) {
      const wade = S.grounded && map.waterAt(S.x, S.z) !== null ? WADE : 1;
      const vx = (-Math.sin(yaw) * iy + Math.cos(yaw) * ix) * U.speed * wade;
      const vz = (-Math.cos(yaw) * iy - Math.sin(yaw) * ix) * U.speed * wade;
      pos.x = S.x + (vx + S.kbx) * dt; pos.z = S.z + (vz + S.kbz) * dt;
      const decay = Math.exp(-8 * dt);
      S.kbx *= decay; S.kbz *= decay;
      map.pushOut(pos, 0.45, S.y);
      blockSteep(map, S, pos);
      map.pushOut(pos, 0.45, S.y);
      S.x = pos.x; S.z = pos.z;
      const g = map.groundAt(S.x, S.z);
      S.vy -= 30 * dt; S.y += S.vy * dt;
      if (S.y <= g) {
        if (!S.grounded) anim.endPose();
        if (!S.grounded && S.vy < -7) { landing(S.x, g, S.z, Math.min(1, -S.vy / 25)); squash = 1; sfx('land'); }
        S.y = g; S.vy = 0; S.grounded = true; S.jumps = 0;
      } else if (S.y - g > 0.05) S.grounded = false;
      moving = Math.hypot(vx, vz) > 0.1;
      if (wade < 1 && moving && Math.random() < dt * 12) splash(S.x, map.waterAt(S.x, S.z) ?? S.y, S.z);
      if (moving) this.turnTo(S, Math.atan2(vx, vz), Math.min(1, dt * 12));
      stepT -= dt;
      if (wade < 1 && moving && stepT <= 0) { stepT = 0.3; sfx('splash'); }
      if (moving && S.grounded && wade === 1 && stepT <= 0) { stepT = 0.2; footstep(S.x, S.y, S.z); sfx('step'); }
      const fast = (U.speed - FAST_FROM) / FAST_FROM;
      if (moving && fast > 0 && Math.random() < dt * 25) speedGhost(S.x, S.y, S.z, Math.min(1, 0.4 + fast * 2));
      S.inv = Math.max(0, S.inv - dt);
    },

    turnTo(S, angle, k) {
      S.face = turned(S.face, angle, k);
    },

    // Looks toward an attack for `hold` seconds; a standing player keeps facing that way.
    aim(S, angle, hold) {
      aimYaw = angle;
      aimT = hold;
      if (!moving) this.turnTo(S, angle, 1);
    },

    sync(dt, S, now, groundAt) {
      anim.update(dt, !S.grounded ? 'Jump' : moving ? 'Run' : 'Idle');
      root.position.set(S.x, S.y, S.z);
      updateYaw(dt, S.face);
      root.rotation.y = yaw;
      bounce(dt, S);
      root.visible = !(S.inv > 0 && !settings.calm && Math.floor(now / 170) % 2);
      const g = groundAt(S.x, S.z);
      shadow.position.set(S.x, g + 0.06, S.z);
      shadow.scale.setScalar(Math.max(0.4, 1 - (S.y - g) * 0.08));
    },
  };
}
