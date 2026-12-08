import { isOpen } from '../screens.js';
import { createLoop } from './loop.js';
import { LOOPS } from './loops.js';
import { setMuffled, setMusic } from './music.js';
import { setListener, sfx } from './sfx.js';

const LOW_HP = 0.25, BEAT_EVERY = 0.85, FINAL_AT = 600, CLOCK_FROM = 10;

// During the boss's roar the music drops out so the arrival sting stands alone.
function theme(phase, S, boss) {
  if (phase === 'title') return 'title';
  if (phase !== 'play' || S.dead || S.winIn > 0) return null;
  if (!boss.on) return 'field';
  if (boss.state === 'roar') return null;
  return boss.final ? 'final' : 'boss';
}

// Chooses music, atmosphere and the ticking cues from the game state, once per frame.
export function createDirector() {
  const ambience = createLoop('ambience');
  let beat = 0, second = 0;

  const atmosphere = S => (LOOPS[`amb_${S.region}`] ? `amb_${S.region}` : 'amb_plaza');

  const heartbeat = (dt, S) => {
    beat -= dt;
    if (S.hp / S.maxHp >= LOW_HP || beat > 0) return;
    beat = BEAT_EVERY;
    sfx('heartbeat');
  };

  const countdownToBoss = S => {
    const left = Math.ceil(FINAL_AT - S.t);
    if (left === second) return;
    second = left;
    if (left > 0 && left <= CLOCK_FROM) sfx('clock');
  };

  return (dt, phase, S, boss, yaw) => {
    setListener(S.x, S.z, yaw);
    setMusic(theme(phase, S, boss), S.dead || boss.on ? 0.6 : 1.2);
    setMuffled(isOpen('pause') || isOpen('levelup') || isOpen('chest'));
    const alive = phase === 'play' && !S.dead;
    ambience(alive ? atmosphere(S) : null, 2);
    if (!alive || S.paused) return;
    heartbeat(dt, S);
    countdownToBoss(S);
  };
}
