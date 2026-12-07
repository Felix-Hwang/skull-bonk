import * as THREE from 'three';
import { createVatInstances, createVatMaterial } from '../vat.js';
import { elasticOut } from '../fx/ease.js';
import { toonMaterial } from '../fx/toon.js';
import { uploadFirst, writeTRS } from '../instancing.js';
import { aimCull, inView } from '../viewcull.js';
import { createShadows } from './shadows.js';
import { ELITE, TYPES } from './types.js';
import { settings } from '../settings.js';

const WHITE = [1, 1, 1], ICE = [0.55, 0.9, 1.7], DEATH = [4, 4, 4];
const BREATHE = `vec3 transformed = vatPosition();
float vatBreath = sin((vatTime + vatAnim.z) * 4.2);
transformed.y *= 1.0 + 0.045 * vatBreath;
transformed.xz *= 1.0 - 0.025 * vatBreath;
transformed.y += 0.025 * (vatBreath + 1.0);`;

// Idle breathing and a slight bob, phased per instance by its clip time offset.
const breathe = shader => {
  shader.vertexShader = shader.vertexShader.replace('vec3 transformed = vatPosition();', BREATHE);
};

// One VAT InstancedMesh per model. Monsters without a baked model fall back to the goblin, tinted.
export function createEnemyRender(vats, scene, max) {
  const groups = {};
  const groupOf = TYPES.map(T => {
    const key = vats[T.id] ? T.id : 'goblin';
    if (!groups[key]) groups[key] = makeGroup(vats[key], scene, max);
    return { g: groups[key], placeholder: key !== T.id };
  });
  const shadows = createShadows(scene, max);
  const attackTime = groupOf.map(({ g }) => g.ATTACK.frames / g.ATTACK.fps);

  function sync(E, time, S, camera) {
    aimCull(camera);
    for (const g of Object.values(groups)) g.n = 0;
    for (let k = 0; k < E.count; k++) {
      const T = TYPES[E.type[k]], { g, placeholder } = groupOf[E.type[k]];
      let s = E.scale[k], sy = s;
      if (E.dying[k]) { const p = 1 - E.dieT[k] / 0.12; s *= 1 + p * 0.5; sy *= 1 + p * 0.3; }
      else if (E.flash[k] > 0) { s *= 1.14; sy *= 0.82; }
      if (E.rise[k] > 0) { const e = elasticOut(1 - E.rise[k]); sy *= e; s *= 0.55 + 0.45 * e; }
      if (!inView(E.x[k], E.y[k], E.z[k], g.reach * Math.max(s, sy))) continue;
      const i = g.n++;
      writeTRS(g.im, i, E.x[k], E.y[k], E.z[k], Math.atan2(S.x - E.x[k], S.z - E.z[k]), s, sy);
      let c = placeholder ? T.tint : WHITE, f = 1;
      if (E.elite[k]) c = ELITE.tint;
      if (E.freeze[k] > 0) c = ICE;
      if (E.dying[k]) c = DEATH;
      else if (E.flash[k] > 0) f = settings.calm ? 1.3 : 2.2;
      else if ((T.behavior === 'phase' || T.behavior === 'haunt')) f = 0.75 + 0.35 * Math.sin(time * 9 + E.phase[k] * 5);
      const o = i * 3;
      g.ic[o] = c[0] * f; g.ic[o + 1] = c[1] * f; g.ic[o + 2] = c[2] * f;
      const attacking = E.atk[k] >= 0 && E.freeze[k] <= 0;
      const clip = attacking ? g.ATTACK : g.RUN;
      g.an[o] = clip.start; g.an[o + 1] = clip.frames;
      g.an[o + 2] = E.freeze[k] > 0 ? -time + E.phase[k] : attacking ? -E.atk[k] : E.phase[k];
    }
    for (const g of Object.values(groups)) {
      g.mesh.count = g.n;
      uploadFirst(g.mesh.instanceMatrix, g.n);
      uploadFirst(g.mesh.instanceColor, g.n);
      uploadFirst(g.mesh.geometry.attributes.vatAnim, g.n);
      g.material.userData.vat.vatTime.value = time;
    }
    shadows.sync(E);
  }

  return { sync, attackTime };
}

// Farthest any baked vertex gets from the feet, padded for the stretch and lift in BREATHE.
function reachOf(positions) {
  let far = 0;
  for (let i = 0; i < positions.length; i += 4) {
    far = Math.max(far, positions[i] ** 2 + positions[i + 1] ** 2 + positions[i + 2] ** 2);
  }
  return Math.sqrt(far) * 1.05 + 0.05;
}

function makeGroup(vat, scene, max) {
  const material = createVatMaterial(vat.texture, 24, {
    normals: vat.normals, emit: !!vat.geometry.attributes._emit, material: toonMaterial({ vertexColors: true }), extend: breathe, key: 'enemy',
  });
  const mesh = createVatInstances(vat, material, max);
  mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(max * 3).fill(1), 3);
  mesh.instanceColor.setUsage(THREE.DynamicDrawUsage);
  mesh.count = 0;
  scene.add(mesh);
  return {
    mesh, material, n: 0, reach: reachOf(vat.texture.image.data),
    im: mesh.instanceMatrix.array, ic: mesh.instanceColor.array, an: mesh.geometry.attributes.vatAnim.array,
    RUN: vat.meta.clips.Run, ATTACK: vat.meta.clips.Attack,
  };
}
