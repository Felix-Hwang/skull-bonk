// Playback rules per effect: gap = shortest time between two plays (s), voices = most copies at once,
// jitter = random pitch spread, keep = not dropped when the global voice limit is reached.
const rule = (gap, voices, jitter = 0) => ({ gap, voices, jitter, keep: false });
const key = (gap = 0.1, voices = 2) => ({ gap, voices, jitter: 0, keep: true });

export const SOUNDS = {
  hit: rule(0.05, 4, 0.12), hit_zap: rule(0.07, 3, 0.1), hit_spirit: rule(0.07, 3, 0.1), hit_soft: rule(0.12, 2, 0.15),
  hit_boss: rule(0.12, 2, 0.08), crit: rule(0.09, 3, 0.08), freeze: rule(0.2, 2, 0.1),

  bone_throw: rule(0.08, 3, 0.1), shockwave: rule(0.2, 2), orbs: rule(0.25, 2, 0.15), shield_up: key(), shield_break: key(),
  boomerang: rule(0.15, 3, 0.1), catch: rule(0.08, 2, 0.1), lightning: rule(0.15, 3, 0.1), bomb_throw: rule(0.15, 2, 0.1),
  explosion: rule(0.09, 4, 0.15), aura: rule(0.45, 1, 0.05), spikes: rule(0.15, 2, 0.1), lance: rule(0.15, 2, 0.08),

  die_jelly: rule(0.06, 3, 0.2), die_bone: rule(0.06, 3, 0.2), die_stone: rule(0.07, 3, 0.2), die_smoke: rule(0.07, 3, 0.2),
  die_soul: rule(0.09, 3, 0.15), die_elite: key(), zombie_revive: rule(0.4, 2, 0.15), spores: rule(0.25, 2, 0.1),
  shot_head: rule(0.2, 2, 0.1), shot_wisp: rule(0.2, 2, 0.1), warn: rule(0.6, 2), dash: rule(0.4, 2, 0.1), golem_slam: rule(0.35, 2, 0.1),
  boss_arrive: key(1, 1), boss_windup: key(), boss_slam: key(0.15, 3), boss_summon: key(), boss_death: key(1, 1),
  treasure: key(1, 1), treasure_flee: key(),

  jump: rule(0.05, 2, 0.06), jump_air: rule(0.05, 2, 0.06), land: rule(0.1, 2, 0.1), step: rule(0.15, 2, 0.25), splash: rule(0.12, 2, 0.2),
  pose: rule(0.3, 1), hurt: key(0.15), heal: rule(0.4, 1), meat: key(), revive: key(1, 1), death: key(1, 1), heartbeat: key(0.5, 1),

  gem: rule(0.045, 5), magnet: key(), chest_fall: rule(0.2, 2), chest_land: rule(0.1, 2, 0.05), chest_open: key(), tick: rule(0.03, 3),
  reward_common: key(), reward_rare: key(), reward_epic: key(), reward_legendary: key(), evolve: key(1, 1),
  levelup: key(0.3, 1), combo: key(), milestone: key(0.5, 1), ring_warning: key(1, 1), ring_spawn: key(),
  shrine_charge: rule(0.2, 3), shrine_bless: key(), shrine_challenge: key(), shrine_spring: key(), challenge_done: key(),
  region: rule(1, 1), clock: key(0.5, 1), record: key(1, 1),

  ui_click: key(0.04, 3), ui_close: key(0.05), ui_tab: key(0.05), ui_select: key(), ui_reroll: key(), ui_banish: key(),
  ui_buy: key(), ui_deny: key(), ui_start: key(0.3, 1), pause: key(), count: key(), go: key(),
  wipe_iris: key(), wipe_slash: key(), wipe_shatter: key(), wipe_jaws: key(), wipe_crystals: key(),
};
