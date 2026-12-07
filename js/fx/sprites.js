import * as THREE from 'three';
import { uploadFirst } from '../instancing.js';
import { addGlowLoad, glowMaterial } from './glow.js';

export const F_TRAIL = 1, F_BURST = 2, F_TWINKLE = 4, F_SMOKE_TRAIL = 8;

const VERT = `
attribute float psize;
attribute vec4 pcolor;
uniform float uScale;
varying vec4 vColor;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mv;
  gl_PointSize = min(psize * uScale / max(0.1, -mv.z), uScale * 0.2);
  vColor = pcolor;
}`;

const DOT = `
float dotAlpha() { return 1.0 - smoothstep(0.0, 1.0, length(gl_PointCoord - 0.5) * 2.0); }`;
const GLOW_FRAG = DOT + `
varying vec4 vColor;
void main() {
  float a = dotAlpha();
  gl_FragColor = glow(vColor.rgb * (1.0 + pow(a, 6.0) * 0.5), vColor.a * a);
}`;
const SMOKE_FRAG = DOT + `
varying vec4 vColor;
void main() {
  gl_FragColor = vec4(vColor.rgb, vColor.a * dotAlpha());
}`;

// Camera-facing point particles: one draw call per layer (additive glow or alpha smoke).
export class SpriteLayer {
  constructor(scene, max, additive) {
    this.max = max;
    this.count = 0;
    this.additive = additive;
    const f = n => new Float32Array(max * n);
    Object.assign(this, {
      px: f(1), py: f(1), pz: f(1), vx: f(1), vy: f(1), vz: f(1),
      life: f(1), maxLife: f(1), s0: f(1), s1: f(1), r: f(1), g: f(1), b: f(1),
      a0: f(1), drag: f(1), grav: f(1), flags: new Uint8Array(max), aux: f(1),
    });
    this.onBurst = null;
    const geo = new THREE.BufferGeometry();
    this.pos = new THREE.BufferAttribute(f(3), 3).setUsage(THREE.DynamicDrawUsage);
    this.col = new THREE.BufferAttribute(f(4), 4).setUsage(THREE.DynamicDrawUsage);
    this.size = new THREE.BufferAttribute(f(1), 1).setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('position', this.pos);
    geo.setAttribute('pcolor', this.col);
    geo.setAttribute('psize', this.size);
    this.uniforms = { uScale: { value: 500 } };
    const mat = additive ? glowMaterial(VERT, GLOW_FRAG, this.uniforms) : new THREE.ShaderMaterial({
      vertexShader: VERT, fragmentShader: SMOKE_FRAG, uniforms: this.uniforms, transparent: true, depthWrite: false,
    });
    this.points = new THREE.Points(geo, mat);
    this.points.frustumCulled = false;
    this.points.renderOrder = additive ? 3 : 2;
    scene.add(this.points);
  }

  // color is [r, g, b] in 0..1 (values above 1 bloom).
  emit(x, y, z, vx, vy, vz, life, size0, size1, color, opts = {}) {
    if (this.count >= this.max) return -1;
    const k = this.count++;
    this.px[k] = x; this.py[k] = y; this.pz[k] = z;
    this.vx[k] = vx; this.vy[k] = vy; this.vz[k] = vz;
    this.life[k] = this.maxLife[k] = life;
    this.s0[k] = size0; this.s1[k] = size1;
    this.r[k] = color[0]; this.g[k] = color[1]; this.b[k] = color[2];
    this.a0[k] = opts.alpha ?? 1;
    this.drag[k] = opts.drag ?? 0;
    this.grav[k] = opts.grav ?? 0;
    this.flags[k] = opts.flags ?? 0;
    this.aux[k] = opts.aux ?? 0;
    return k;
  }

  remove(k) {
    const L = --this.count;
    for (const a of [this.px, this.py, this.pz, this.vx, this.vy, this.vz, this.life, this.maxLife, this.s0, this.s1,
      this.r, this.g, this.b, this.a0, this.drag, this.grav, this.flags, this.aux]) a[k] = a[L];
  }

  update(dt, groundAt) {
    for (let k = 0; k < this.count; k++) {
      this.life[k] -= dt;
      if (this.life[k] <= 0) {
        if (this.flags[k] & F_BURST && this.onBurst) this.onBurst(this, k);
        this.remove(k); k--; continue;
      }
      const damp = Math.max(0, 1 - this.drag[k] * dt);
      this.vx[k] *= damp; this.vy[k] = this.vy[k] * damp - this.grav[k] * dt; this.vz[k] *= damp;
      this.px[k] += this.vx[k] * dt; this.py[k] += this.vy[k] * dt; this.pz[k] += this.vz[k] * dt;
      if (this.grav[k] > 0 && groundAt) {
        const g = groundAt(this.px[k], this.pz[k]) + 0.05;
        if (this.py[k] < g) { this.py[k] = g; this.vy[k] *= -0.3; this.vx[k] *= 0.6; this.vz[k] *= 0.6; }
      }
      if (this.flags[k] & (F_TRAIL | F_SMOKE_TRAIL) && this.onTrail) this.onTrail(this, k, dt);
    }
    this.write();
  }

  write() {
    const p = this.pos.array, c = this.col.array, s = this.size.array;
    let load = 0;
    for (let k = 0; k < this.count; k++) {
      const t = 1 - this.life[k] / this.maxLife[k];
      p[k * 3] = this.px[k]; p[k * 3 + 1] = this.py[k]; p[k * 3 + 2] = this.pz[k];
      let a = this.a0[k] * Math.min(1, (1 - t) * 3);
      if (this.flags[k] & F_TWINKLE) a *= 0.8 + 0.2 * Math.sin(this.life[k] * 14 + k);
      c[k * 4] = this.r[k]; c[k * 4 + 1] = this.g[k]; c[k * 4 + 2] = this.b[k]; c[k * 4 + 3] = a;
      s[k] = this.s0[k] + (this.s1[k] - this.s0[k]) * t;
      load += a * s[k] * s[k];
    }
    if (this.additive) addGlowLoad(load);
    this.points.geometry.setDrawRange(0, this.count);
    for (const attr of [this.pos, this.col, this.size]) uploadFirst(attr, this.count);
  }

  setScale(camera, viewHeight) {
    this.uniforms.uScale.value = viewHeight / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2));
  }

  clear() { this.count = 0; }
}
