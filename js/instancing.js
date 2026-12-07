import * as THREE from 'three';

// Writes a Y-rotation + uniform scale + translation matrix straight into an instance buffer.
export function writeTRS(arr, i, x, y, z, ry, s, sy = s) {
  const c = Math.cos(ry) * s, sn = Math.sin(ry) * s, o = i * 16;
  arr[o] = c; arr[o + 1] = 0; arr[o + 2] = -sn; arr[o + 3] = 0;
  arr[o + 4] = 0; arr[o + 5] = sy; arr[o + 6] = 0; arr[o + 7] = 0;
  arr[o + 8] = sn; arr[o + 9] = 0; arr[o + 10] = c; arr[o + 11] = 0;
  arr[o + 12] = x; arr[o + 13] = y; arr[o + 14] = z; arr[o + 15] = 1;
}

// Sends only the first `count` items to the GPU; the buffers are sized for the worst case.
export function uploadFirst(attr, count) {
  if (!count) return;
  attr.clearUpdateRanges();
  attr.addUpdateRange(0, count * attr.itemSize);
  attr.needsUpdate = true;
}

// One InstancedMesh per primitive of a glTF node (a node can carry several materials).
export class InstancedModel {
  constructor(node, max, scene) {
    this.parts = [];
    node.traverse(o => {
      if (!o.isMesh) return;
      const m = new THREE.InstancedMesh(o.geometry, o.material, max);
      m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      m.frustumCulled = false;
      m.count = 0;
      scene.add(m);
      this.parts.push(m);
    });
  }

  set(i, x, y, z, ry, s = 1, sy = s) {
    for (const p of this.parts) writeTRS(p.instanceMatrix.array, i, x, y, z, ry, s, sy);
  }

  commit(count) {
    for (const p of this.parts) { p.count = count; uploadFirst(p.instanceMatrix, count); }
  }
}
