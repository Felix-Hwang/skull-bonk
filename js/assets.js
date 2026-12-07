import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { loadVat } from './vat.js';
import { loadMapData } from './terrain.js';
import { CODEX_MONSTERS, TYPES } from './enemies/types.js';
import { loadFxAssets } from './fx/fxassets.js';
import { toonFrom } from './fx/toon.js';
import { createProgress, fractionOf } from './loadprogress.js';

const BASE = 'assets/models/';
const WEIGHTS = { map: 6, skeleton: 2, king: 1, pickups: 1, vats: 3, mapData: 1, portraits: 1, fx: 1 };
const MODELS = { map: 'map.glb', skeleton: 'skeleton.glb', king: 'goblin_king.glb', pickups: 'pickups.glb' };

function toToon(root) {
  const cache = new Map();
  const convert = m => cache.get(m) ?? cache.set(m, toonFrom(m)).get(m);
  root.traverse(o => { if (o.isMesh) o.material = convert(o.material); });
}

// Per-monster VATs; a monster whose model has not been baked yet falls back to the goblin.
async function loadEnemyVats(loader, progress) {
  const { baked } = await fetch(BASE + 'enemies.json').then(r => r.json());
  const ids = TYPES.filter(t => baked.includes(t.id)).map(t => t.id);
  const vats = {};
  let done = 0;
  await Promise.all(ids.map(async id => {
    vats[id] = await loadVat(loader, `${BASE}enemy_${id}_vat.glb`, `${BASE}enemy_${id}_vat.json`);
    progress.set('vats', ++done / ids.length);
  }));
  progress.set('vats', 1);
  return vats;
}

// Codex portraits are only shown later, but fetching them now keeps every request inside the boot screen.
async function loadPortraits(progress) {
  let done = 0;
  await Promise.all(CODEX_MONSTERS.map(({ id }) => new Promise(resolve => {
    const img = new Image();
    img.onload = img.onerror = () => { progress.set('portraits', ++done / CODEX_MONSTERS.length); resolve(); };
    img.src = `img/monsters/${id}.png`;
  })));
}

export async function loadAssets(onProgress) {
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const progress = createProgress(WEIGHTS, onProgress);
  const load = (key, file) => loader.loadAsync(BASE + file, e => progress.set(key, fractionOf(e))).then(g => (progress.set(key, 1), g));

  const entries = Object.entries(MODELS);
  const [gltfs, vats, mapData, effects] = await Promise.all([
    Promise.all(entries.map(([k, f]) => load(k, f))),
    loadEnemyVats(loader, progress),
    loadMapData(BASE + 'map.json').then(d => (progress.set('mapData', 1), d)),
    loadFxAssets(loader).then(a => (progress.set('fx', 1), a)),
    loadPortraits(progress),
  ]);
  const out = { vats, mapData, effects };
  entries.forEach(([k], i) => { toToon(gltfs[i].scene); out[k] = gltfs[i]; });
  progress.finish();
  return out;
}
