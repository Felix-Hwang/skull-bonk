import { createChestOpening } from './chestopen.js';
import { ChunkLayer } from './chunks.js';
import { Decals } from './decals.js';
import { Flipbooks } from './flipbook.js';
import { updateGlowGain } from './glow.js';
import { FlashLights } from './lights.js';
import { MeshFx } from './meshfx.js';
import { Ribbons } from './ribbons.js';
import { Rings } from './rings.js';
import { F_SMOKE_TRAIL, F_TRAIL, SpriteLayer } from './sprites.js';
import { fxTexture } from './textures.js';

// Shared effect systems. Call initFx once, then fx.update every frame with the effect clock.
export const fx = { q: 1, ready: false };

const timers = [];
const CHIPS = ['bone', 'rock', 'blob', 'gem'];
const CHIP_MAX = 300;

export function initFx(scene, camera, groundAt, quality, assets) {
  const glow = new SpriteLayer(scene, 4000, true);
  const smoke = new SpriteLayer(scene, 1200, false);
  Object.assign(fx, {
    q: quality, scene, camera, groundAt, glow, smoke,
    chunks: new ChunkLayer(scene, 600),
    debris: Object.fromEntries(CHIPS.map(c => [c, new ChunkLayer(scene, CHIP_MAX, assets.shapes[`chip_${c}`])])),
    mesh: new MeshFx(scene, assets.shapes),
    flip: new Flipbooks(scene, assets.atlas),
    chest: createChestOpening(scene, assets.shapes),
    shapes: assets.shapes,
    atlas: assets.atlas,
    ribbons: new Ribbons(scene),
    rings: new Rings(scene),
    decals: new Decals(scene),
    lights: new FlashLights(scene),
    ready: true,
  });
  glow.onTrail = (layer, k, dt) => {
    if (Math.random() > dt * 60) return;
    const c = [layer.r[k], layer.g[k], layer.b[k]];
    if (layer.flags[k] & F_TRAIL) {
      layer.emit(layer.px[k], layer.py[k], layer.pz[k], (Math.random() - 0.5), -1, (Math.random() - 0.5), 0.35, layer.s0[k] * 0.6, 0, c);
    }
    if (layer.flags[k] & F_SMOKE_TRAIL) {
      smoke.emit(layer.px[k], layer.py[k], layer.pz[k], 0, 0.6, 0, 0.6, 0.3, 0.9, [0.35, 0.32, 0.3], { alpha: 0.5 });
    }
  };
}

const TEXTURES = ['ring', 'disc', 'beam', 'scorch', 'crack', 'rune'];

// Builds the lazy canvas textures and uploads them before the first frame.
export function warmFx(renderer) {
  for (const name of TEXTURES) renderer.initTexture(fxTexture(name));
  renderer.initTexture(fx.atlas);
}

// Scales a particle count by the quality setting.
export const n = k => Math.max(1, Math.round(k * fx.q));

export function after(delay, fn) { timers.push({ t: delay, fn }); }

export function updateFx(dt, camera, viewHeight) {
  for (let i = timers.length - 1; i >= 0; i--) {
    if ((timers[i].t -= dt) <= 0) { const { fn } = timers[i]; timers.splice(i, 1); fn(); }
  }
  fx.glow.setScale(camera, viewHeight);
  fx.smoke.setScale(camera, viewHeight);
  fx.glow.update(dt, fx.groundAt);
  fx.smoke.update(dt, null);
  fx.chunks.update(dt, fx.groundAt);
  for (const layer of Object.values(fx.debris)) layer.update(dt, fx.groundAt);
  fx.mesh.update(dt);
  fx.flip.update(dt);
  fx.chest.update(dt);
  fx.ribbons.update(dt, camera);
  fx.rings.update(dt, fx.groundAt);
  fx.decals.update(dt);
  fx.lights.update(dt);
  updateGlowGain(dt);
}

export function clearFx() {
  timers.length = 0;
  const systems = [fx.glow, fx.smoke, fx.chunks, fx.ribbons, fx.rings, fx.decals, fx.lights, fx.mesh, fx.flip, fx.chest];
  for (const s of [...systems, ...Object.values(fx.debris)]) s.clear();
}
