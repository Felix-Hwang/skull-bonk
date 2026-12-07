import * as THREE from 'three';

// Vertex animation texture (VAT) playback for InstancedMesh.
// Texture layout: one row per baked frame, one texel per source vertex (looked up by the
// `_vatindex` attribute baked into the GLB), RGBA float32 = glTF-space position.
// Optional normal texture (meta.normals): same layout, RGBA uint8, xyz = normal * 0.5 + 0.5.

function dataTexture(data, meta, type) {
  const t = new THREE.DataTexture(data, meta.vertexCount, meta.frameCount, THREE.RGBAFormat, type);
  t.minFilter = t.magFilter = THREE.NearestFilter;
  t.needsUpdate = true;
  return t;
}

export async function loadVat(loader, glbUrl, metaUrl) {
  const [gltf, meta] = await Promise.all([
    loader.loadAsync(glbUrl),
    fetch(metaUrl).then(r => r.json()),
  ]);
  const base = new URL(metaUrl, location.href);
  const bytes = name => fetch(new URL(name, base)).then(r => r.arrayBuffer());
  const [pos, nrm] = await Promise.all([bytes(meta.texture), meta.normals ? bytes(meta.normals) : null]);
  const texture = dataTexture(new Float32Array(pos), meta, THREE.FloatType);
  const normals = nrm ? dataTexture(new Uint8Array(nrm), meta, THREE.UnsignedByteType) : null;

  let source = null;
  gltf.scene.traverse(o => { if (o.isMesh && !source) source = o; });
  return { geometry: source.geometry, texture, normals, meta };
}

const VAT_HEAD = `
uniform sampler2D vatTex;
uniform float vatTime;
uniform float vatFps;
attribute float _vatindex;
attribute vec3 vatAnim; // x: first frame row, y: frame count, z: time offset (s)
float vatF() { return mod((vatTime + vatAnim.z) * vatFps, vatAnim.y); }
ivec2 vatRow(float f) { return ivec2(int(_vatindex + 0.5), int(vatAnim.x + f)); }
vec3 vatPosition() {
  float f = vatF(), f0 = floor(f);
  vec3 a = texelFetch(vatTex, vatRow(f0), 0).xyz;
  vec3 b = texelFetch(vatTex, vatRow(mod(f0 + 1.0, vatAnim.y)), 0).xyz;
  return mix(a, b, f - f0);
}`;

const VAT_NORMAL = `
uniform sampler2D vatNrm;
vec3 vatNormal() {
  float f = vatF(), f0 = floor(f);
  vec3 a = texelFetch(vatNrm, vatRow(f0), 0).xyz;
  vec3 b = texelFetch(vatNrm, vatRow(mod(f0 + 1.0, vatAnim.y)), 0).xyz;
  return normalize(mix(a, b, f - f0) * 2.0 - 1.0);
}`;

// Injects VAT playback into any built-in material's vertex shader. With normals, `vatNormal()` exists too.
export function patchVat(shader, uniforms, normals) {
  Object.assign(shader.uniforms, uniforms);
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', `#include <common>${VAT_HEAD}${normals ? VAT_NORMAL : ''}`)
    .replace('#include <begin_vertex>', 'vec3 transformed = vatPosition();');
  if (normals) {
    shader.vertexShader = shader.vertexShader.replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vatNormal();');
  }
}

// Glow mask baked per vertex (`_EMIT`): those vertices emit their own vertex color.
function patchEmit(shader) {
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nattribute float _emit;\nvarying float vEmit;')
    .replace('#include <color_vertex>', '#include <color_vertex>\nvEmit = _emit;');
  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>', '#include <common>\nvarying float vEmit;')
    .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += vColor.rgb * vEmit;');
}

export function vatUniforms(texture, normals, fps = 24) {
  const u = { vatTex: { value: texture }, vatTime: { value: 0 }, vatFps: { value: fps } };
  if (normals) u.vatNrm = { value: normals };
  return u;
}

// material: the base material to animate (default toon). emit: the geometry has a `_emit` glow mask.
// extend(shader): extra shader patches.
export function createVatMaterial(texture, fps = 24, { normals = null, emit = false, material = null, extend = null, key = '' } = {}) {
  const m = material ?? new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
  if (!normals) m.flatShading = true;
  const uniforms = vatUniforms(texture, normals, fps);
  m.userData.vat = uniforms;
  m.customProgramCacheKey = () => `vat:${!!normals}:${emit}:${key}`;
  m.onBeforeCompile = shader => {
    patchVat(shader, uniforms, !!normals);
    if (emit) patchEmit(shader);
    extend?.(shader);
  };
  return m;
}

export function createVatInstances(vat, material, count) {
  const geometry = vat.geometry.clone();
  const anim = new THREE.InstancedBufferAttribute(new Float32Array(count * 3), 3);
  anim.setUsage(THREE.DynamicDrawUsage);
  geometry.setAttribute('vatAnim', anim);
  const mesh = new THREE.InstancedMesh(geometry, material, count);
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  mesh.frustumCulled = false;
  return mesh;
}
