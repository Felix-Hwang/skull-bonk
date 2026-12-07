import * as THREE from 'three';
import { uploadFirst, writeTRS } from '../instancing.js';
import { inView } from '../viewcull.js';

const RADIUS = 0.55;

// Soft round blob under every enemy; shrinks as flyers rise so their height reads on slopes.
export function createShadows(scene, max) {
  const geo = new THREE.CircleGeometry(RADIUS, 12).rotateX(-Math.PI / 2);
  const mat = new THREE.MeshBasicMaterial({
    color: 0x000000, transparent: true, opacity: 0.28, depthWrite: false,
    polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
  });
  const mesh = new THREE.InstancedMesh(geo, mat, max);
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  mesh.frustumCulled = false;
  mesh.count = 0;
  mesh.renderOrder = 1;
  scene.add(mesh);
  const arr = mesh.instanceMatrix.array;

  function sync(E) {
    let n = 0;
    for (let k = 0; k < E.count; k++) {
      if (E.dying[k]) continue;
      const lift = E.yoff[k], s = E.scale[k] * Math.max(0.35, 1 - lift * 0.25), y = E.y[k] - lift + 0.06;
      if (!inView(E.x[k], y, E.z[k], RADIUS * s)) continue;
      writeTRS(arr, n++, E.x[k], y, E.z[k], 0, s, 1);
    }
    mesh.count = n;
    uploadFirst(mesh.instanceMatrix, n);
  }

  return { sync };
}
