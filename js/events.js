import * as THREE from 'three';
import { TAG_CHALLENGE } from './enemies/index.js';
import { unlockedTiers } from './enemies/types.js';
import { shrineUse } from './fx/eventfx.js';
import { fx } from './fx/index.js';
import { COLORS } from './fx/presets.js';
import { fxTexture } from './fx/textures.js';
import { showBanner } from './hud.js';
import { t } from './i18n/index.js';

const TREASURE_EVERY = 90, CHARGE_TIME = 5, SHRINE_R = 3, CHALLENGE_ELITES = 6;
const KINDS = {
  bless: { color: [1.8, 1.5, 0.5] },
  challenge: { color: [2.2, 0.4, 0.3] },
  spring: { color: [0.4, 1.6, 2.2] },
};

function shrineMesh(scene, color) {
  const g = new THREE.Group();
  const stone = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.45, 1.4, 6), new THREE.MeshLambertMaterial({ color: 0x8a8296, flatShading: true }));
  stone.position.y = 0.7;
  const gem = new THREE.Mesh(new THREE.OctahedronGeometry(0.45), new THREE.MeshBasicMaterial({ color: new THREE.Color(...color) }));
  gem.position.y = 2.2;
  const rune = new THREE.Mesh(new THREE.PlaneGeometry(SHRINE_R * 2, SHRINE_R * 2).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({
    map: fxTexture('rune'), color: new THREE.Color(...color).multiplyScalar(0.6), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  rune.position.y = 0.1;
  g.add(stone, gem, rune);
  scene.add(g);
  return { g, gem, rune };
}

// Map events: a fleeing treasure goblin every 90 s and one-shot shrines spread over the four regions.
export function createEvents(scene, map, enemies, hooks) {
  const h = map.meta.half * 0.55;
  const spots = map.meta.shrines ?? [
    { x: -h, z: -h, kind: 'bless' }, { x: h, z: -h, kind: 'challenge' }, { x: -h, z: h, kind: 'challenge' }, { x: h, z: h, kind: 'bless' },
    { x: -h * 0.5, z: 0, kind: 'spring' }, { x: h * 0.5, z: 0, kind: 'spring' },
  ];
  const shrines = spots.map(s => {
    const p = map.pushOut({ x: s.x, z: s.z }, 2);
    return { ...s, x: p.x, z: p.z, y: map.groundAt(p.x, p.z), used: false, charge: 0, left: 0, ...shrineMesh(scene, KINDS[s.kind].color) };
  });
  let treasureT = TREASURE_EVERY;

  const use = (s, S) => {
    s.used = true;
    shrineUse(s.x, s.y, s.z, KINDS[s.kind].color);
    showBanner(t('banner.shrine', { name: t(`shrine.${s.kind}`) }));
    if (s.kind === 'spring') hooks.heal(S.maxHp * 0.5);
    if (s.kind === 'bless') hooks.bless(s);
    if (s.kind === 'challenge') {
      const tier = unlockedTiers(S.t) - 1;
      s.left = 0;
      for (let i = 0; i < CHALLENGE_ELITES; i++) {
        const a = i / CHALLENGE_ELITES * Math.PI * 2;
        const k = enemies.spawn(S, s.x + Math.cos(a) * 9, s.z + Math.sin(a) * 9, Math.max(0, tier - (i % 2)), true);
        if (k < 0) continue;
        enemies.tag[k] = TAG_CHALLENGE;
        enemies.grp[k] = shrines.indexOf(s) + 1;
        s.left++;
      }
      if (s.left === 0) hooks.challengeDone(s);
    }
  };

  return {
    shrines,
    clear() {
      treasureT = TREASURE_EVERY;
      for (const s of shrines) { s.used = false; s.charge = 0; s.left = 0; s.g.visible = true; }
    },
    onTaggedDeath(tag, grp) {
      const s = tag === TAG_CHALLENGE ? shrines[grp - 1] : null;
      if (s && s.left > 0 && --s.left === 0) hooks.challengeDone(s);
    },
    update(dt, S) {
      if ((treasureT -= dt) <= 0) { treasureT = TREASURE_EVERY; enemies.spawnTreasure(S); showBanner(t('banner.treasureGoblin')); }
      for (const s of shrines) {
        if (s.used) continue;
        const inside = Math.hypot(S.x - s.x, S.z - s.z) < SHRINE_R;
        if (s.kind === 'bless') {
          s.charge = inside ? s.charge + dt : Math.max(0, s.charge - dt * 2);
          if (inside && Math.random() < dt * 30) {
            const a = Math.random() * Math.PI * 2;
            fx.glow.emit(s.x + Math.cos(a) * SHRINE_R, s.y + 0.2, s.z + Math.sin(a) * SHRINE_R, -Math.cos(a) * 2, 2, -Math.sin(a) * 2, 0.8, 0.4, 0, COLORS.gold);
          }
          if (s.charge >= CHARGE_TIME) use(s, S);
        } else if (inside) use(s, S);
      }
    },
    sync(time) {
      for (const s of shrines) {
        s.g.position.set(s.x, s.y, s.z);
        s.gem.visible = !s.used;
        s.gem.position.y = 2.2 + Math.sin(time * 2) * 0.15;
        s.gem.rotation.y = time;
        s.rune.rotation.y = -time * 0.5;
        s.rune.material.opacity = s.used ? 0.1 : 0.5 + (s.charge / CHARGE_TIME) * 0.5;
        s.rune.scale.setScalar(s.kind === 'bless' ? 1 - (s.charge / CHARGE_TIME) * 0.6 : 1);
      }
    },
  };
}
