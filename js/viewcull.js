import * as THREE from 'three';

const frustum = new THREE.Frustum(), viewProjection = new THREE.Matrix4(), sphere = new THREE.Sphere();

export function aimCull(camera) {
  // The camera has moved since three.js last refreshed its matrices.
  camera.updateMatrixWorld();
  frustum.setFromProjectionMatrix(viewProjection.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
}

export function inView(x, y, z, radius) {
  sphere.center.set(x, y, z);
  sphere.radius = radius;
  return frustum.intersectsSphere(sphere);
}
