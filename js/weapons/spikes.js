import * as THREE from 'three';
import { hitBoss, hitEnemy } from '../combat.js';
import { fx } from '../fx/index.js';
import { spikeErupt, spikeRise, spikeWarn } from '../fx/areafx.js';
import { COLORS } from '../fx/presets.js';
import { uploadFirst, writeTRS } from '../instancing.js';
import { eachInRadius, lv } from './targeting.js';
import { sfx } from '../audio/sfx.js';

const MAX = 48, RANGE = 10, COOLDOWN = 2, WARN = 0.25, LIFE = 0.7;
const COUNT = [2, 3, 4, 5, 6], DMG = [20, 26, 32, 40, 50];

function spikeMesh(scene) {
  const mesh = new THREE.InstancedMesh(fx.shapes.fangs, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }), MAX);
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  mesh.frustumCulled = false;
  mesh.count = 0;
  scene.add(mesh);
  return mesh;
}

export const spikes = {
  id: 'spikes', icon: 'spikes',
  levels: { dmg: DMG, count: COUNT },
  create({ scene, enemies, boss, S, U, map }) {
    const mesh = spikeMesh(scene);
    const list = [];
    let timer = 1;

    const erupt = (s, w) => {
      const r = 1.3 * U.area;
      eachInRadius(enemies, s.x, s.z, r, k => {
        hitEnemy(enemies, k, lv(DMG, w.lv), { src: 'spikes', fx: COLORS.bone, knock: 0.6, fromX: s.x, fromZ: s.z });
        enemies.shock[k] = Math.max(enemies.shock[k], 0.4);
      });
      if (boss.on && Math.hypot(boss.x - s.x, boss.z - s.z) < r + 1.2) hitBoss(boss, lv(DMG, w.lv), 'spikes', COLORS.bone);
      spikeErupt(s.x, s.y, s.z);
      sfx('spikes', { x: s.x, z: s.z });
    };

    return {
      clear() { list.length = 0; timer = 1; mesh.count = 0; },
      update(dt, w) {
        if ((timer -= dt) <= 0) {
          timer = COOLDOWN / U.rate;
          const targets = [];
          eachInRadius(enemies, S.x, S.z, RANGE, k => targets.push(k));
          const n = Math.min(targets.length, lv(COUNT, w.lv) + U.amount);
          for (let i = 0; i < n; i++) {
            const k = targets.splice(Math.floor(Math.random() * targets.length), 1)[0];
            const x = enemies.x[k], z = enemies.z[k], y = map.groundAt(x, z);
            list.push({ x, z, y, t: 0, done: false, rot: Math.random() * 6 });
            fx.decals.add('crack', x, y, z, 1.3, [0.12, 0.09, 0.07], 2, 0.7);
            spikeWarn(x, y, z, WARN);
          }
        }
        for (let i = list.length - 1; i >= 0; i--) {
          const s = list[i];
          s.t += dt;
          if (!s.done && s.t >= WARN) { s.done = true; erupt(s, w); }
          if (s.t >= WARN + LIFE) list.splice(i, 1);
        }
      },
      sync() {
        const m = mesh.instanceMatrix.array;
        let c = 0;
        for (const s of list) {
          if (s.t < WARN) continue;
          const p = (s.t - WARN) / LIFE, h = p > 0.7 ? (1 - p) / 0.3 : spikeRise(p / 0.2);
          writeTRS(m, c++, s.x, s.y - 0.1, s.z, s.rot, 1.15 * U.area, Math.max(0.01, 1.35 * h * U.area));
        }
        mesh.count = c;
        uploadFirst(mesh.instanceMatrix, c);
      },
    };
  },
};
