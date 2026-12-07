// What happened during the current run, kept for the results screen.
const SAMPLE_EVERY = 2, KILL_WINDOW = 10;

const fresh = () => ({
  hits: {}, killer: null, closest: { f: 1, t: 0, src: null }, timeline: [], marks: [],
  bigHit: null, kills: [], peakKills: 0, chests: 0, sampleT: 0,
});

export const runlog = fresh();

export function resetRunlog() { Object.assign(runlog, fresh()); }

export function logSample(dt, S) {
  runlog.sampleT -= dt;
  if (runlog.sampleT > 0) return;
  runlog.sampleT = SAMPLE_EVERY;
  runlog.timeline.push([S.t, Math.max(0, S.hp / S.maxHp)]);
}

export function logHurt(S, src, dmg) {
  const row = runlog.hits[src] ??= { dmg: 0, n: 0 };
  row.dmg += dmg; row.n++;
  const f = Math.max(0, S.hp / S.maxHp);
  runlog.killer = { src, dmg, t: S.t, region: S.region };
  runlog.timeline.push([S.t, f]);
  if (f < runlog.closest.f) runlog.closest = { f, t: S.t, src };
}

export function logHit(dmg, src, crit) {
  if (!runlog.bigHit || dmg > runlog.bigHit.dmg) runlog.bigHit = { dmg, src, crit };
}

export function logKill(t) {
  const { kills } = runlog;
  kills.push(t);
  while (kills[0] < t - KILL_WINDOW) kills.shift();
  runlog.peakKills = Math.max(runlog.peakKills, kills.length);
}

export function logMark(kind, t) { runlog.marks.push({ kind, t }); }
export function logChest() { runlog.chests++; }
