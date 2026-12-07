// Draws every object once during boot so geometry, textures and shader variants reach the GPU before the first run:
// culled map chunks, hidden effects and empty instanced meshes would otherwise upload on first sight and stall the first seconds.
function forceDrawable(scene) {
  const saved = [];
  scene.traverse(o => {
    if (o.userData.skipWarmup) return;
    saved.push({ o, visible: o.visible, culled: o.frustumCulled, count: o.isInstancedMesh ? o.count : 0 });
    o.visible = true;
    o.frustumCulled = false;
    if (o.isInstancedMesh && o.count === 0) o.count = 1;
  });
  return () => saved.forEach(({ o, visible, culled, count }) => {
    o.visible = visible;
    o.frustumCulled = culled;
    if (o.isInstancedMesh) o.count = count;
  });
}

// Auto quality can switch bloom on mid-run, so its shaders and targets are built now even when the run starts without it.
export function uploadEverything(view, frames = 2) {
  const restore = forceDrawable(view.scene);
  const bloomWas = view.post.bloomOn;
  try {
    view.post.setBloom(true);
    for (let i = 0; i < frames; i++) { view.post.update(0, 0); view.post.render(); }
    view.renderer.getContext().finish();
  } finally {
    view.post.setBloom(bloomWas);
    restore();
  }
}
