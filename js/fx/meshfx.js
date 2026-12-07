import * as THREE from 'three';
import { uploadFirst } from '../instancing.js';
import { addGlowLoad, glowMaterial } from './glow.js';

const SHAPES = ['crescent', 'crown', 'dome', 'burst', 'spear', 'swirl', 'sigil', 'column', 'rays', 'wisp', 'shard'];
const TIMED = 48, HELD = 64;
const LOAD_SCALE = 0.6;

const VERT = `
attribute vec4 tint;
varying vec4 vTint;
varying vec2 vShade;
void main() {
  vTint = tint;
  vShade = vec2(uv.x, 1.0 - uv.y);
  gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0);
}`;
const FRAG = `
varying vec4 vTint;
varying vec2 vShade;
void main() {
  gl_FragColor = glow(mix(vTint.rgb, vec3(1.2), vShade.x * 0.35), vShade.y * vTint.a);
}`;

const matrix = new THREE.Matrix4(), position = new THREE.Vector3(), scale = new THREE.Vector3();
const euler = new THREE.Euler(0, 0, 0, 'YXZ'), turn = new THREE.Quaternion();
const easeOut = p => 1 - (1 - p) ** 3;

class Pool {
  constructor(scene, geometry, material) {
    const geo = geometry.clone();
    this.tint = new THREE.InstancedBufferAttribute(new Float32Array((TIMED + HELD) * 4), 4).setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('tint', this.tint);
    this.mesh = new THREE.InstancedMesh(geo, material, TIMED + HELD);
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 3;
    this.mesh.count = 0;
    scene.add(this.mesh);
    this.items = [];
    this.held = [];
    this.n = 0;
  }

  write(x, y, z, yaw, tilt, sx, sy, color, alpha) {
    const i = this.n++;
    euler.set(tilt, yaw, 0);
    matrix.compose(position.set(x, y, z), turn.setFromEuler(euler), scale.set(sx, sy, sx));
    this.mesh.setMatrixAt(i, matrix);
    this.tint.array.set(color, i * 4);
    this.tint.array[i * 4 + 3] = alpha;
    addGlowLoad(alpha * sx * sx * LOAD_SCALE);
  }

  writeTimed(it, dt) {
    const p = it.t / it.life, e = easeOut(p);
    const s = it.s0 + (it.s1 - it.s0) * e, h = it.h0 + (it.h1 - it.h0) * e;
    const fade = it.hold ? Math.min(1, (1 - p) * 3) : 1 - p;
    if (it.follow) { it.x = it.follow.x; it.z = it.follow.z; it.y = (it.follow.y ?? it.y - it.dy) + it.dy; }
    it.y += it.rise * dt;
    this.write(it.x, it.y, it.z, it.yaw + it.spin * it.t, it.tilt, s, h, it.color, it.alpha * fade);
  }

  flush(dt) {
    this.n = 0;
    for (let i = this.items.length - 1; i >= 0; i--) {
      const it = this.items[i];
      if ((it.t += dt) >= it.life) { this.items.splice(i, 1); continue; }
      if (it.t >= 0) this.writeTimed(it, dt);
    }
    for (const h of this.held) this.write(...h);
    this.held.length = 0;
    this.mesh.count = this.n;
    uploadFirst(this.mesh.instanceMatrix, this.n);
    uploadFirst(this.tint, this.n);
  }
}

// Blender-made glow shapes: one draw call per shape, one shared shader.
export class MeshFx {
  constructor(scene, shapes) {
    const material = glowMaterial(VERT, FRAG, {}, { side: THREE.DoubleSide });
    this.pools = Object.fromEntries(SHAPES.map(name => [name, new Pool(scene, shapes[name], material)]));
  }

  // A one-shot shape growing from s0 to s1 (height h0 to h1, in the shape's own units) while it fades.
  spawn(name, x, y, z, color, { s0 = 1, s1 = s0, h0 = s0, h1 = s1, life = 0.4, yaw = 0, tilt = 0, spin = 0,
    rise = 0, alpha = 0.9, hold = false, delay = 0, follow = null, dy = 0 } = {}) {
    const pool = this.pools[name];
    if (pool.items.length >= TIMED) pool.items.shift();
    pool.items.push({ x, y, z, color, s0, s1, h0, h1, life, yaw, tilt, spin, rise, alpha, hold, follow, dy, t: -delay });
  }

  // Draws a shape for this frame only; call every frame for things that ride along (blades, sigils, halos).
  draw(name, x, y, z, color, size, height = size, yaw = 0, alpha = 0.8, tilt = 0) {
    const pool = this.pools[name];
    if (pool.held.length < HELD) pool.held.push([x, y, z, yaw, tilt, size, height, color, alpha]);
  }

  update(dt) { for (const name of SHAPES) this.pools[name].flush(dt); }

  clear() {
    for (const pool of Object.values(this.pools)) { pool.items.length = 0; pool.held.length = 0; pool.mesh.count = 0; }
  }
}
