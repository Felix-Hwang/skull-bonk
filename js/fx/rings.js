import * as THREE from 'three';
import { fxTexture } from './textures.js';

const POOL = 32;
const plane = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2);
const tube = new THREE.CylinderGeometry(1, 1, 1, 16, 1, true).translate(0, 0.5, 0);

const VARIANTS = {
  ring: ['ring', THREE.AdditiveBlending],
  pillar: ['beam', THREE.AdditiveBlending],
  telegraph: ['disc', THREE.NormalBlending],
  rune: ['rune', THREE.AdditiveBlending],
};

function makeMaterials() {
  const out = {};
  for (const [kind, [texture, blending]] of Object.entries(VARIANTS)) {
    out[kind] = new THREE.MeshBasicMaterial({ map: fxTexture(texture), blending, transparent: true, depthWrite: false, side: THREE.DoubleSide });
  }
  return out;
}

// Pooled one-shot shapes: expanding ground rings, light pillars and telegraph circles.
export class Rings {
  constructor(scene) {
    this.items = [];
    for (let i = 0; i < POOL; i++) {
      const mats = makeMaterials();
      // One slot starts as a tube so the boot warmup uploads both shapes.
      const mesh = new THREE.Mesh(i ? plane : tube, mats.ring);
      mesh.visible = false;
      mesh.frustumCulled = false;
      mesh.renderOrder = 2;
      scene.add(mesh);
      this.items.push({ mesh, mats, t: 0, life: 0, kind: '', r0: 0, r1: 0, h: 0, alpha: 1, follow: null, spin: 0 });
    }
  }

  // A free slot, else the most progressed one. Only a new telegraph may take over a telegraph, so danger warnings never vanish; null when nothing may be taken.
  take(kind) {
    let best = null;
    for (const it of this.items) {
      if (!it.mesh.visible) return it;
      if (it.kind === 'telegraph' && kind !== 'telegraph') continue;
      if (!best || it.t / it.life > best.t / best.life) best = it;
    }
    return best;
  }

  start(kind, x, y, z, color, life, opts) {
    const it = this.take(kind);
    if (!it) return null;
    const m = it.mesh, mat = it.mats[kind];
    Object.assign(it, { kind, t: 0, life, r0: opts.r0 ?? 0, r1: opts.r1 ?? 1, h: opts.h ?? 0,
      alpha: opts.alpha ?? 1, follow: opts.follow ?? null, spin: opts.spin ?? 0 });
    m.geometry = kind === 'pillar' ? tube : plane;
    m.material = mat;
    mat.color.setRGB(color[0], color[1], color[2]);
    m.position.set(x, y, z);
    m.rotation.set(0, 0, 0);
    m.visible = true;
    this.apply(it, 0);
    return it;
  }

  ring(x, y, z, r1, color, life = 0.4, r0 = 0.3) { return this.start('ring', x, y + 0.12, z, color, life, { r0, r1 }); }
  pillar(x, y, z, r, h, color, life = 0.8) { return this.start('pillar', x, y, z, color, life, { r0: r, r1: r * 0.4, h }); }
  telegraph(x, y, z, r, color, life) { return this.start('telegraph', x, y + 0.1, z, color, life, { r0: r * 0.2, r1: r, alpha: 0.55 }); }
  rune(follow, r, color, life) { return this.start('rune', follow.x, follow.y, follow.z, color, life, { r0: r, r1: r, follow, spin: 1.2 }); }

  apply(it, p) {
    const m = it.mesh, mat = m.material;
    if (it.kind === 'pillar') {
      const r = it.r0 + (it.r1 - it.r0) * p;
      m.scale.set(r, it.h * (0.4 + 0.6 * Math.min(1, p * 4)), r);
      mat.opacity = it.alpha * (1 - p);
      return;
    }
    const ease = it.kind === 'telegraph' ? p : 1 - (1 - p) * (1 - p);
    m.scale.setScalar(it.r0 + (it.r1 - it.r0) * ease);
    if (it.kind === 'telegraph') mat.opacity = it.alpha * (0.5 + 0.5 * Math.sin(p * 30));
    else if (it.kind === 'rune') mat.opacity = it.alpha * Math.min(1, (1 - p) * 4, p * 8);
    else mat.opacity = it.alpha * (1 - p);
  }

  update(dt, groundAt) {
    for (const it of this.items) {
      if (!it.mesh.visible) continue;
      it.t += dt;
      if (it.t >= it.life) { it.mesh.visible = false; continue; }
      if (it.follow) it.mesh.position.set(it.follow.x, groundAt(it.follow.x, it.follow.z) + 0.15, it.follow.z);
      if (it.spin) it.mesh.rotation.y += it.spin * dt;
      this.apply(it, it.t / it.life);
    }
  }

  clear() { for (const it of this.items) it.mesh.visible = false; }
}
