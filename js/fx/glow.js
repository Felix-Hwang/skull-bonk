import * as THREE from 'three';
import { settings } from '../settings.js';

// Keeps glowing effects readable. They blend "over" with partial coverage instead of purely adding, their color is
// capped without losing its hue, and all of them dim together when the screen gets crowded.
export const glowGain = { value: 1 };

const PEAK = 1.2, COVER = 0.7;
const FULL_LOAD = 520, MIN_GAIN = 0.35, CALM_GAIN = 0.65;
let load = 0;

export const GLOW_GLSL = `
uniform float uGain;
vec4 glow(vec3 rgb, float a) {
  rgb /= max(1.0, max(rgb.r, max(rgb.g, rgb.b)) / ${PEAK.toFixed(2)});
  a *= uGain;
  return vec4(rgb * a, a * ${COVER.toFixed(2)});
}`;

export function glowMaterial(vertexShader, fragmentShader, uniforms = {}, extra = {}) {
  return new THREE.ShaderMaterial({
    vertexShader,
    fragmentShader: GLOW_GLSL + fragmentShader,
    uniforms: { uGain: glowGain, ...uniforms },
    transparent: true, depthWrite: false,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    ...extra,
  });
}

// Each system reports roughly how much glow it is drawing this frame (opacity x size squared).
export function addGlowLoad(amount) { load += amount; }

export function updateGlowGain(dt) {
  const crowd = Math.max(MIN_GAIN, Math.min(1, FULL_LOAD / Math.max(1, load)));
  const target = crowd * (settings.calm ? CALM_GAIN : 1);
  glowGain.value += (target - glowGain.value) * Math.min(1, dt * 6);
  load = 0;
}
