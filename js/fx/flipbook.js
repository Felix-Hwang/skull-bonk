import * as THREE from 'three';
import { uploadFirst } from '../instancing.js';
import { addGlowLoad, glowMaterial } from './glow.js';

const MAX = 80, GRID = 8, FRAMES = 16;
const SEQUENCE = { blast: 0, zap: 1, puff: 2, flare: 3 };
const LOAD_SCALE = 0.35;

const VERT = `
attribute vec4 tint;
attribute vec3 cell;
varying vec4 vTint;
varying vec2 vUv;
void main() {
  vec3 center = instanceMatrix[3].xyz;
  float size = length(instanceMatrix[0].xyz);
  float c = cos(cell.y), s = sin(cell.y);
  vec2 corner = mat2(c, s, -s, c) * position.xy * size;
  float col = mod(cell.x, ${GRID}.0), row = floor(cell.x / ${GRID}.0);
  vUv = (vec2(col, row) + vec2(uv.x, 1.0 - uv.y)) / ${GRID}.0;
  vTint = tint;
  if (cell.z > 0.5) {
    gl_Position = projectionMatrix * viewMatrix * vec4(center + vec3(corner.x, 0.0, -corner.y), 1.0);
  } else {
    vec4 mv = viewMatrix * vec4(center, 1.0);
    mv.xy += corner;
    gl_Position = projectionMatrix * mv;
  }
}`;
const FRAG = `
uniform sampler2D map;
varying vec4 vTint;
varying vec2 vUv;
void main() {
  vec2 t = texture2D(map, vUv).rg;
  float a = smoothstep(0.02, 0.65, t.r) * vTint.a;
  if (a < 0.01) discard;
  vec3 body = vTint.rgb * mix(0.35, 1.05, t.r * t.r);
  gl_FragColor = glow(mix(body, vec3(1.3, 1.15, 0.6) * max(vTint.r, max(vTint.g, vTint.b)) * 0.7, t.g * 0.7), a);
}`;

const matrix = new THREE.Matrix4();

// Camera-facing (or ground-flat) animated sprites from the Blender atlas, in a single draw call.
export class Flipbooks {
  constructor(scene, atlas) {
    const geo = new THREE.PlaneGeometry(2, 2);
    this.tint = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4).setUsage(THREE.DynamicDrawUsage);
    this.cell = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 3), 3).setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('tint', this.tint);
    geo.setAttribute('cell', this.cell);
    this.mesh = new THREE.InstancedMesh(geo, glowMaterial(VERT, FRAG, { map: { value: atlas } }, { side: THREE.DoubleSide }), MAX);
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 4;
    this.mesh.count = 0;
    scene.add(this.mesh);
    this.items = [];
  }

  // size is the half-width in metres.
  play(name, x, y, z, color, size, { life = 0.45, alpha = 0.9, rise = 0, flat = false, grow = 1, rot = Math.random() * 6.283, delay = 0 } = {}) {
    if (this.items.length >= MAX) this.items.shift();
    this.items.push({ seq: SEQUENCE[name], x, y, z, color, size, life, alpha, rise, flat, grow, rot, t: -delay });
  }

  update(dt) {
    let n = 0;
    for (let i = this.items.length - 1; i >= 0; i--) {
      const it = this.items[i];
      if ((it.t += dt) >= it.life) { this.items.splice(i, 1); continue; }
      if (it.t >= 0) this.write(n++, it, dt);
    }
    this.mesh.count = n;
    for (const attr of [this.mesh.instanceMatrix, this.tint, this.cell]) uploadFirst(attr, n);
  }

  write(n, it, dt) {
    const p = it.t / it.life, size = it.size * (1 + (it.grow - 1) * p);
    it.y += it.rise * dt;
    matrix.makeScale(size, size, size).setPosition(it.x, it.y, it.z);
    this.mesh.setMatrixAt(n, matrix);
    this.tint.array.set(it.color, n * 4);
    this.tint.array[n * 4 + 3] = it.alpha;
    this.cell.setXYZ(n, it.seq * FRAMES + Math.min(FRAMES - 1, Math.floor(p * FRAMES)), it.rot, it.flat ? 1 : 0);
    addGlowLoad(it.alpha * (1 - p) * size * size * LOAD_SCALE);
  }

  clear() { this.items.length = 0; this.mesh.count = 0; }
}
