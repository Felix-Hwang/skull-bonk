import * as THREE from 'three';

const BASE = 'assets/models/', PREFIX = 'fx_';

// Effect meshes and flipbooks made in Blender (assets/blender/vfx.py, vfx_atlas.py).
export async function loadFxAssets(loader) {
  const [gltf, image] = await Promise.all([
    loader.loadAsync(BASE + 'fx.glb'),
    new THREE.ImageBitmapLoader().loadAsync(BASE + 'fx_atlas.webp'),
  ]);
  const shapes = {};
  gltf.scene.traverse(o => { if (o.isMesh) shapes[o.name.slice(PREFIX.length)] = o.geometry; });
  const atlas = new THREE.Texture(image);
  atlas.flipY = false;
  atlas.needsUpdate = true;
  return { shapes, atlas };
}
