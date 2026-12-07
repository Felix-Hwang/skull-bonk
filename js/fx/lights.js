import * as THREE from 'three';
import { allowFlash } from './safety.js';

const COUNT = 2, INTENSITY = 0.14;

// A fixed pool of point lights (always in the scene so shaders never recompile) for brief flashes.
export class FlashLights {
  constructor(scene) {
    this.items = [];
    for (let i = 0; i < COUNT; i++) {
      const light = new THREE.PointLight(0xffffff, 0, 12, 1.5);
      scene.add(light);
      this.items.push({ light, t: 0, life: 1, peak: 0 });
    }
  }

  flash(x, y, z, color, peak = 30, life = 0.25, range = 12) {
    if (!allowFlash()) return;
    let it = this.items[0];
    for (const c of this.items) if (c.t >= c.life || c.light.intensity < it.light.intensity) it = c;
    it.light.position.set(x, y, z);
    it.light.color.setRGB(color[0], color[1], color[2]);
    it.light.distance = range;
    Object.assign(it, { t: 0, life, peak });
  }

  update(dt) {
    for (const it of this.items) {
      it.t += dt;
      const p = it.t / it.life;
      it.light.intensity = p >= 1 ? 0 : it.peak * INTENSITY * (1 - p) * (1 - p);
    }
  }

  clear() { for (const it of this.items) { it.t = it.life; it.light.intensity = 0; } }
}
