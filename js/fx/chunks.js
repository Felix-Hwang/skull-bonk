import * as THREE from 'three';
import { uploadFirst } from '../instancing.js';

// Tumbling lit debris; pass a Blender chip geometry, or none for plain dirt cubes.
export class ChunkLayer {
  constructor(scene, max, geometry = null) {
    this.max = max;
    this.count = 0;
    const f = () => new Float32Array(max);
    Object.assign(this, {
      px: f(), py: f(), pz: f(), vx: f(), vy: f(), vz: f(), rx: f(), ry: f(), spin: f(),
      life: f(), maxLife: f(), size: f(), grav: f(),
    });
    this.mesh = new THREE.InstancedMesh(geometry ?? new THREE.BoxGeometry(1, 1, 1),
      new THREE.MeshLambertMaterial({ flatShading: true, vertexColors: !!geometry }), max);
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(max * 3), 3);
    this.mesh.instanceColor.setUsage(THREE.DynamicDrawUsage);
    this.mesh.frustumCulled = false;
    this.mesh.count = 0;
    scene.add(this.mesh);
  }

  emit(x, y, z, vx, vy, vz, life, size, color, grav = 22) {
    if (this.count >= this.max) return;
    const k = this.count++;
    this.px[k] = x; this.py[k] = y; this.pz[k] = z;
    this.vx[k] = vx; this.vy[k] = vy; this.vz[k] = vz;
    this.rx[k] = Math.random() * 6; this.ry[k] = Math.random() * 6; this.spin[k] = (Math.random() - 0.5) * 18;
    this.life[k] = this.maxLife[k] = life;
    this.size[k] = size; this.grav[k] = grav;
    this.mesh.instanceColor.array.set(color, k * 3);
  }

  remove(k) {
    const L = --this.count;
    for (const a of [this.px, this.py, this.pz, this.vx, this.vy, this.vz, this.rx, this.ry, this.spin,
      this.life, this.maxLife, this.size, this.grav]) a[k] = a[L];
    const c = this.mesh.instanceColor.array;
    c[k * 3] = c[L * 3]; c[k * 3 + 1] = c[L * 3 + 1]; c[k * 3 + 2] = c[L * 3 + 2];
  }

  update(dt, groundAt) {
    const m = this.mesh.instanceMatrix.array;
    for (let k = 0; k < this.count; k++) {
      if ((this.life[k] -= dt) <= 0) { this.remove(k); k--; continue; }
      this.vy[k] -= this.grav[k] * dt;
      this.px[k] += this.vx[k] * dt; this.py[k] += this.vy[k] * dt; this.pz[k] += this.vz[k] * dt;
      const g = groundAt(this.px[k], this.pz[k]) + this.size[k] * 0.5;
      if (this.py[k] < g) {
        this.py[k] = g; this.vy[k] *= -0.35; this.vx[k] *= 0.55; this.vz[k] *= 0.55; this.spin[k] *= 0.5;
      }
      this.rx[k] += this.spin[k] * dt; this.ry[k] += this.spin[k] * 0.7 * dt;
      const s = this.size[k] * Math.min(1, this.life[k] / this.maxLife[k] * 3);
      writeRot(m, k, this.px[k], this.py[k], this.pz[k], this.rx[k], this.ry[k], s);
    }
    this.mesh.count = this.count;
    uploadFirst(this.mesh.instanceMatrix, this.count);
    uploadFirst(this.mesh.instanceColor, this.count);
  }

  clear() { this.count = 0; this.mesh.count = 0; }
}

// Rotation X then Y, uniform scale, translation.
function writeRot(m, i, x, y, z, ax, ay, s) {
  const cx = Math.cos(ax), sx = Math.sin(ax), cy = Math.cos(ay), sy = Math.sin(ay), o = i * 16;
  m[o] = cy * s; m[o + 1] = 0; m[o + 2] = -sy * s; m[o + 3] = 0;
  m[o + 4] = sy * sx * s; m[o + 5] = cx * s; m[o + 6] = cy * sx * s; m[o + 7] = 0;
  m[o + 8] = sy * cx * s; m[o + 9] = -sx * s; m[o + 10] = cy * cx * s; m[o + 11] = 0;
  m[o + 12] = x; m[o + 13] = y; m[o + 14] = z; m[o + 15] = 1;
}
