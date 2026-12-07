import * as THREE from 'three';
import { uploadFirst } from '../instancing.js';
import { glowMaterial } from './glow.js';

const MAXR = 192, PTS = 12, MIN_SEG = 0.18;

const VERT = `
attribute vec4 color;
varying vec4 vColor;
void main() {
  vColor = color;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}`;
const FRAG = `
varying vec4 vColor;
void main() { gl_FragColor = glow(vColor.rgb, vColor.a * 0.85); }`;

// Camera-facing ribbons: projectile trails (follow a moving head) and lightning bolts (fixed points).
export class Ribbons {
  constructor(scene) {
    this.pts = new Float32Array(MAXR * PTS * 3);
    this.n = new Uint8Array(MAXR);
    this.color = new Float32Array(MAXR * 3);
    this.width = new Float32Array(MAXR);
    this.alpha = new Float32Array(MAXR);
    this.fade = new Float32Array(MAXR);
    this.taper = new Uint8Array(MAXR);
    this.state = new Uint8Array(MAXR);   // 0 free, 1 attached, 2 fading
    this.free = [];
    for (let i = MAXR - 1; i >= 0; i--) this.free.push(i);

    const geo = new THREE.BufferGeometry();
    this.posAttr = new THREE.BufferAttribute(new Float32Array(MAXR * PTS * 2 * 3), 3).setUsage(THREE.DynamicDrawUsage);
    this.colAttr = new THREE.BufferAttribute(new Float32Array(MAXR * PTS * 2 * 4), 4).setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('position', this.posAttr);
    geo.setAttribute('color', this.colAttr);
    const idx = [];
    for (let r = 0; r < MAXR; r++) for (let i = 0; i < PTS - 1; i++) {
      const a = (r * PTS + i) * 2;
      idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
    }
    geo.setIndex(idx);
    this.mesh = new THREE.Mesh(geo, glowMaterial(VERT, FRAG, {}, { side: THREE.DoubleSide }));
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 3;
    scene.add(this.mesh);
  }

  alloc(color, width, fade, taper) {
    const r = this.free.pop();
    if (r === undefined) return -1;
    this.color.set(color, r * 3);
    this.width[r] = width; this.alpha[r] = 1; this.fade[r] = fade; this.taper[r] = taper ? 1 : 0;
    this.n[r] = 0;
    return r;
  }

  trail(color, width = 0.25) {
    const r = this.alloc(color, width, 4, true);
    if (r >= 0) this.state[r] = 1;
    return r;
  }

  push(r, x, y, z) {
    if (r < 0) return;
    const p = this.pts, o = r * PTS * 3;
    if (this.n[r] > 1) {
      const dx = x - p[o + 3], dy = y - p[o + 4], dz = z - p[o + 5];
      if (dx * dx + dy * dy + dz * dz < MIN_SEG * MIN_SEG) { p[o] = x; p[o + 1] = y; p[o + 2] = z; return; }
    }
    p.copyWithin(o + 3, o, o + (PTS - 1) * 3);
    p[o] = x; p[o + 1] = y; p[o + 2] = z;
    this.n[r] = Math.min(PTS, this.n[r] + 1);
  }

  end(r) { if (r >= 0 && this.state[r] === 1) this.state[r] = 2; }

  // points: flat [x,y,z,...] up to PTS points; fades out over `life` seconds.
  bolt(points, color, width, life) {
    const r = this.alloc(color, width, 1 / life, false);
    if (r < 0) return;
    const count = Math.min(PTS, points.length / 3);
    this.pts.set(points.subarray ? points.subarray(0, count * 3) : points.slice(0, count * 3), r * PTS * 3);
    this.n[r] = count;
    this.state[r] = 2;
  }

  update(dt, camera) {
    const cam = camera.position, p = this.pts, pos = this.posAttr.array, col = this.colAttr.array;
    let slot = 0;
    for (let r = 0; r < MAXR; r++) {
      if (this.state[r] === 0) continue;
      if (this.state[r] === 2 && (this.alpha[r] -= this.fade[r] * dt) <= 0) {
        this.state[r] = 0; this.free.push(r); continue;
      }
      const n = this.n[r];
      if (n < 2) continue;
      this.writeRibbon(r, n, slot++, cam, p, pos, col);
    }
    this.mesh.geometry.setDrawRange(0, slot * (PTS - 1) * 6);
    uploadFirst(this.posAttr, slot * PTS * 2);
    uploadFirst(this.colAttr, slot * PTS * 2);
  }

  writeRibbon(r, n, slot, cam, p, pos, col) {
    const o = r * PTS * 3, cr = this.color[r * 3], cg = this.color[r * 3 + 1], cb = this.color[r * 3 + 2];
    for (let i = 0; i < PTS; i++) {
      const j = Math.min(i, n - 1), a = Math.max(0, j - 1), b = Math.min(n - 1, j + 1);
      const x = p[o + j * 3], y = p[o + j * 3 + 1], z = p[o + j * 3 + 2];
      let tx = p[o + a * 3] - p[o + b * 3], ty = p[o + a * 3 + 1] - p[o + b * 3 + 1], tz = p[o + a * 3 + 2] - p[o + b * 3 + 2];
      const vx = cam.x - x, vy = cam.y - y, vz = cam.z - z;
      let sx = ty * vz - tz * vy, sy = tz * vx - tx * vz, sz = tx * vy - ty * vx;
      const t = this.taper[r] ? 1 - j / (n - 1) : 1;
      const w = this.width[r] * (this.taper[r] ? 0.3 + 0.7 * t : 1) / (Math.hypot(sx, sy, sz) || 1);
      sx *= w; sy *= w; sz *= w;
      const v = (slot * PTS + i) * 2;
      pos[v * 3] = x + sx; pos[v * 3 + 1] = y + sy; pos[v * 3 + 2] = z + sz;
      pos[v * 3 + 3] = x - sx; pos[v * 3 + 4] = y - sy; pos[v * 3 + 5] = z - sz;
      const al = this.alpha[r] * t;
      const c = v * 4;
      col[c] = col[c + 4] = cr; col[c + 1] = col[c + 5] = cg; col[c + 2] = col[c + 6] = cb; col[c + 3] = col[c + 7] = al;
    }
  }

  clear() {
    this.free.length = 0;
    for (let i = MAXR - 1; i >= 0; i--) { this.state[i] = 0; this.free.push(i); }
  }
}
