// Run state (S) and player stats (U), shared by every system.
export const S = { god: false };
export const U = {};

export function resetState() {
  Object.assign(S, {
    t: 0, x: 0, z: 0, y: 0, vy: 0, grounded: true, jumps: 0, face: 0, kbx: 0, kbz: 0,
    hp: 100, maxHp: 100, lvl: 1, xp: 0, next: 6, kills: 0, inv: 0, shield: 0,
    dead: false, paused: true, spawnAcc: 0, nextBoss: 120, region: null,
    combo: 0, comboT: 0, bestCombo: 0, levelPending: 0,
    weapons: [{ id: 'bone', lv: 1, evo: false }], items: {}, banished: new Set(),
    rerolls: 2, banishes: 1, won: false, winIn: 0, ended: false, soulsPaid: 0, endless: false, finalBoss: false, bossKills: 0, revives: 0,
  });
  Object.assign(U, {
    might: 1, rate: 1, amount: 0, pierce: 0, speed: 7, magnet: 3.2, area: 1, knock: 1,
    crit: 0.05, critDmg: 2, armor: 0, regen: 0, lifesteal: 0, luck: 0, xpMul: 1,
    extraJumps: 0, thorns: 0, explodeChance: 0, freezeChance: 0,
  });
}
