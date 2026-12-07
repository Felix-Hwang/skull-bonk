import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { settings } from '../settings.js';
import { allowFlash } from './safety.js';

const MAX_FLASH = 0.16, MAX_HURT = 0.55, CALM_HURT = 0.3;
const BLOOM = 0.3, CALM_BLOOM = 0.16;

const FinalShader = {
  uniforms: {
    tDiffuse: { value: null },
    uVignette: { value: 0.2 },
    uChroma: { value: 0 },
    uFlash: { value: new THREE.Vector4(1, 1, 1, 0) },
    uTint: { value: new THREE.Vector4(1, 0.1, 0.15, 0) },
    uSat: { value: 1.08 },
    uDark: { value: 0 },
    uZoom: { value: 0 },
  },
  vertexShader: `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `
uniform sampler2D tDiffuse;
uniform float uVignette, uChroma, uSat, uDark, uZoom;
uniform vec4 uFlash, uTint;
varying vec2 vUv;
void main() {
  vec2 c = (vUv - 0.5) * (1.0 - uZoom);
  float r2 = dot(c, c);
  vec2 off = c * uChroma * r2 * 4.0;
  vec3 col = vec3(texture2D(tDiffuse, c + 0.5 + off).r, texture2D(tDiffuse, c + 0.5).g, texture2D(tDiffuse, c + 0.5 - off).b);
  col /= max(1.0, max(col.r, max(col.g, col.b)));
  float l = dot(col, vec3(0.299, 0.587, 0.114));
  col = mix(vec3(l), col, uSat);
  float edge = smoothstep(0.12, 0.5, r2);
  col *= 1.0 - edge * uVignette - uDark;
  col = mix(col, uTint.rgb, uTint.a * edge);
  col = mix(col, uFlash.rgb, uFlash.a);
  gl_FragColor = vec4(max(col, 0.0), 1.0);
}`,
};

// Bloom + final grade pass (vignette, chromatic pulse, screen flash, damage tint, low-HP desaturation).
export function createPost(renderer, scene, camera, useBloom, samples) {
  const target = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples });
  const composer = new EffectComposer(renderer, target);
  composer.setPixelRatio(1);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), BLOOM, 0.3, 0.9);
  bloom.enabled = useBloom;
  composer.addPass(bloom);
  const final = new ShaderPass(FinalShader);
  composer.addPass(final);
  composer.addPass(new OutputPass());
  const u = final.uniforms;
  const pulses = { chroma: 0, flash: 0, tint: 0, dark: 0, darkTarget: 0, zoom: 0 };

  return {
    composer,
    setSize(w, h) { composer.setSize(w, h); },
    setBloom(on) { bloom.enabled = on; },
    get bloomOn() { return bloom.enabled; },
    chroma(a) { if (!settings.calm) pulses.chroma = Math.max(pulses.chroma, a); },
    flash(color, a) {
      if (!allowFlash()) return;
      u.uFlash.value.set(color[0], color[1], color[2], 0);
      pulses.flash = Math.max(pulses.flash, Math.min(MAX_FLASH, a * 0.6));
    },
    hurt(a) { pulses.tint = Math.max(pulses.tint, Math.min(settings.calm ? CALM_HURT : MAX_HURT, a)); },
    punch(a) { pulses.zoom = Math.max(pulses.zoom, a); },
    darken(target) { pulses.darkTarget = target; },
    lowHp: 0,
    update(dt, time) {
      pulses.chroma = Math.max(0, pulses.chroma - dt * 0.06);
      pulses.flash = Math.max(0, pulses.flash - dt * 0.7);
      bloom.strength = settings.calm ? CALM_BLOOM : BLOOM;
      pulses.tint = Math.max(0, pulses.tint - dt * 1.8);
      pulses.zoom = Math.max(0, pulses.zoom - dt * 0.25);
      pulses.dark += (pulses.darkTarget - pulses.dark) * Math.min(1, dt * 4);
      const beat = this.lowHp > 0 ? this.lowHp * (0.5 + 0.5 * Math.sin(time * 7)) : 0;
      u.uChroma.value = pulses.chroma;
      u.uFlash.value.w = pulses.flash;
      u.uTint.value.w = Math.min(0.85, pulses.tint + beat * 0.45);
      u.uSat.value = 1.08 - this.lowHp * 0.6;
      u.uDark.value = pulses.dark;
      u.uZoom.value = pulses.zoom;
    },
    render() { composer.render(); },
  };
}
