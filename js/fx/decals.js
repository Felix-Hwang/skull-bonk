import * as THREE from 'three';
import { fxTexture } from './textures.js';

const MAX = 48;
const matrix = new THREE.Matrix4(), size3 = new THREE.Vector3();

const VERT = `
attribute float ialpha;
attribute vec3 icolor;
varying vec2 vUv;
varying float vAlpha;
varying vec3 vColor;
void main() {
  vUv = uv;
  vAlpha = ialpha;
  vColor = icolor;
  gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0);
}`;
const FRAG = `
uniform sampler2D map;
varying vec2 vUv;
varying float vAlpha;
varying vec3 vColor;
void main() {
  vec4 t = texture2D(map, vUv);
  gl_FragColor = vec4(vColor * t.rgb, t.a * vAlpha);
}`;

// Flat marks on the ground (scorch, cracks, frost, poison) that fade after a few seconds.
class DecalKind {
  constructor(scene, texture) {
    this.n = 0;
    const geo = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2);
    this.alpha = new THREE.InstancedBufferAttribute(new Float32Array(MAX), 1).setUsage(THREE.DynamicDrawUsage);
    this.color = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 3), 3);
    geo.setAttribute('ialpha', this.alpha);
    geo.setAttribute('icolor', this.color);
    this.mesh = new THREE.InstancedMesh(geo, new THREE.ShaderMaterial({
      vertexShader: VERT, fragmentShader: FRAG, uniforms: { map: { value: fxTexture(texture) } },
      transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2,
    }), MAX);
    this.mesh.frustumCulled = false;
    this.mesh.count = MAX;
    this.mesh.renderOrder = 1;
    this.life = new Float32Array(MAX);
    this.maxLife = new Float32Array(MAX);
    this.peak = new Float32Array(MAX);
    scene.add(this.mesh);
  }

  add(x, y, z, size, color, life, peak) {
    const i = this.n++ % MAX;
    matrix.makeRotationY(Math.random() * 6.283).scale(size3.set(size, 1, size)).setPosition(x, y + 0.06, z);
    this.mesh.setMatrixAt(i, matrix);
    this.mesh.instanceMatrix.needsUpdate = true;
    this.color.setXYZ(i, color[0], color[1], color[2]);
    this.color.needsUpdate = true;
    this.life[i] = this.maxLife[i] = life;
    this.peak[i] = peak;
  }

  update(dt) {
    const a = this.alpha.array;
    for (let i = 0; i < MAX; i++) {
      if (this.life[i] <= 0) { a[i] = 0; continue; }
      this.life[i] -= dt;
      a[i] = this.peak[i] * Math.min(1, this.life[i] / (this.maxLife[i] * 0.4));
    }
    this.alpha.needsUpdate = true;
  }

  clear() { this.life.fill(0); }
}

export class Decals {
  constructor(scene) {
    this.kinds = {
      scorch: new DecalKind(scene, 'scorch'),
      crack: new DecalKind(scene, 'crack'),
    };
  }

  add(kind, x, y, z, size, color, life = 5, peak = 0.75) { this.kinds[kind].add(x, y, z, size, color, life, peak); }
  update(dt) { for (const k of Object.values(this.kinds)) k.update(dt); }
  clear() { for (const k of Object.values(this.kinds)) k.clear(); }
}
