import * as THREE from 'three';
import { elasticOut } from './ease.js';
import { toonMaterial } from './toon.js';

const SIZE = 1.5, WIND_UP = 0.12, SWING = 0.45, OPEN_ANGLE = -1.95, LINGER = 3.2, SHRINK = 0.25;
const HINGE_Y = 0.5, HINGE_Z = -0.3;

// The chest the player just picked up, left standing for a moment while its lid swings open.
export function createChestOpening(scene, shapes) {
  // The lid is a hollow half cylinder, so its inside has to draw once it swings open.
  const material = toonMaterial({ vertexColors: true, side: THREE.DoubleSide });
  const root = new THREE.Group();
  const lid = new THREE.Mesh(shapes.chest_lid, material);
  lid.position.set(0, HINGE_Y, HINGE_Z);
  root.add(new THREE.Mesh(shapes.chest_base, material), lid);
  root.visible = false;
  scene.add(root);
  let t = 0;

  return {
    play(x, y, z, yaw) {
      t = 0;
      root.position.set(x, y, z);
      root.rotation.y = yaw;
      root.visible = true;
    },
    update(dt) {
      if (!root.visible) return;
      t += dt;
      if (t > LINGER) { root.visible = false; return; }
      const open = Math.max(0, t - WIND_UP) / SWING;
      lid.rotation.x = open > 0 ? OPEN_ANGLE * elasticOut(Math.min(1, open)) : 0;
      const squash = t < WIND_UP ? Math.sin(t / WIND_UP * Math.PI) * 0.18 : 0;
      const size = SIZE * Math.min(1, (LINGER - t) / SHRINK);
      root.scale.set(size * (1 + squash), size * (1 - squash), size * (1 + squash));
    },
    clear() { root.visible = false; },
  };
}
