import * as THREE from 'three';
import { resetFovKick, tickFovKick } from './fx/punch.js';
import { shakeOffset } from './fx/shake.js';
import { uploadEverything } from './warmup.js';

const COMPILE_WAIT_MS = 12000;
const SKY = 0x8fd0ff;
const BASE_FOV = 60, PITCH = 0.78;

// Renders at `scale` × the viewport's CSS size (never above the device pixel ratio); resH caps the height for benchmarks.
export function createView(canvas, container, antialias) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(SKY);
  scene.fog = new THREE.Fog(SKY, 36, 88);
  // fog hides everything past 88 m, so the far plane can cull map chunks
  const camera = new THREE.PerspectiveCamera(BASE_FOV, 16 / 9, 0.1, 95);
  const hemi = new THREE.HemisphereLight(0xe4f4ff, 0x7a7048, 1.2);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff1d6, 1.6);
  sun.position.set(30, 50, 20);
  scene.add(sun);

  const view = {
    renderer, scene, camera, hemi, sun, antialias, post: null,
    resH: 9999, scale: 1, cssW: 1, cssH: 1, height: 1,
    resize() {
      view.cssW = Math.max(1, container.clientWidth);
      view.cssH = Math.max(1, container.clientHeight);
      const k = Math.min(view.scale, devicePixelRatio || 1);
      const h = Math.max(1, Math.min(view.resH, Math.round(view.cssH * k)));
      const w = Math.max(1, Math.round(h * view.cssW / view.cssH));
      renderer.setSize(w, h, false);
      view.post?.setSize(w, h);
      view.height = h;
      camera.aspect = view.cssW / view.cssH;
      camera.updateProjectionMatrix();
    },
  };
  let resizePending = 0;
  new ResizeObserver(() => {
    if (resizePending) return;
    resizePending = requestAnimationFrame(() => { resizePending = 0; view.resize(); });
  }).observe(container);
  view.resize();
  return view;
}

const FOLLOW = 4, FOLLOW_Y = 2.2, FOLLOW_ZOOM = 8, FOLLOW_GROUND = 6, FOV_DECAY = 7;
const MAX_LAG = 3.5, MAX_LAG_Y = 2.5, EYE = 1.6, CLEARANCE = 1.2;
const focus = new THREE.Vector3(), eye = new THREE.Vector3(), shake = { x: 0, y: 0, z: 0, roll: 0 };
let zoomSmooth = NaN, groundSmooth = NaN;

const damp = (rate, dt) => 1 - Math.exp(-rate * dt);

function clampLag(S) {
  const dx = focus.x - S.x, dz = focus.z - S.z, d = Math.hypot(dx, dz);
  if (d > MAX_LAG) { const k = MAX_LAG / d; focus.x = S.x + dx * k; focus.z = S.z + dz * k; }
  focus.y = Math.min(S.y + EYE + MAX_LAG_Y, Math.max(S.y + EYE - MAX_LAG_Y, focus.y));
}

function updateFocus(S, dt) {
  const kh = damp(FOLLOW, dt);
  focus.x += (S.x - focus.x) * kh;
  focus.z += (S.z - focus.z) * kh;
  focus.y += (S.y + EYE - focus.y) * damp(FOLLOW_Y, dt);
  clampLag(S);
}

// Orbit position from the smoothed focus; shake is added after smoothing.
function placeCamera(camera, yaw, zoom, dt, groundAt) {
  zoomSmooth = Number.isNaN(zoomSmooth) ? zoom : zoomSmooth + (zoom - zoomSmooth) * damp(FOLLOW_ZOOM, dt);
  const flat = Math.cos(PITCH) * zoomSmooth;
  eye.set(focus.x + Math.sin(yaw) * flat, focus.y + Math.sin(PITCH) * zoomSmooth, focus.z + Math.cos(yaw) * flat);
  const ground = groundAt(eye.x, eye.z);
  groundSmooth = Number.isNaN(groundSmooth) ? ground : groundSmooth + (ground - groundSmooth) * damp(FOLLOW_GROUND, dt);
  eye.y = Math.max(eye.y, groundSmooth + CLEARANCE);
  shakeOffset(dt, shake);
  camera.position.set(eye.x + shake.x, eye.y + shake.y, eye.z + shake.z);
  camera.lookAt(focus.x + shake.x * 0.5, focus.y + shake.y * 0.5, focus.z + shake.z * 0.5);
  camera.rotateZ(shake.roll);
}

function applyFov(camera, dt) {
  const fov = BASE_FOV + tickFovKick(dt, FOV_DECAY);
  if (camera.fov !== fov) { camera.fov = fov; camera.updateProjectionMatrix(); }
}

// Third-person follow: the focus trails the player, the camera orbits the focus.
export function followCamera(camera, S, yaw, zoom, dt, groundAt) {
  updateFocus(S, dt);
  placeCamera(camera, yaw, zoom, dt, groundAt);
  applyFov(camera, dt);
}

export function snapCamera(S) {
  focus.set(S.x, S.y + EYE, S.z);
  zoomSmooth = groundSmooth = NaN;
  resetFovKick();
}

export async function prewarm(view) {
  const ready = view.renderer.compileAsync(view.scene, view.camera).catch(() => {});
  await Promise.race([ready, new Promise(done => setTimeout(done, COMPILE_WAIT_MS))]);
  if (view.post) uploadEverything(view);
}
