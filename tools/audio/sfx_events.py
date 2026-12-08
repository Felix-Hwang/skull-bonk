"""Chests, rewards, shrines and run milestones."""
from dsp import decay, sine, sweep
from instruments import bell, horn, marimba, taiko, whistle, woodblock, xylo
from mix import one_shot
from sfx_core import knock
from sfx_weapons import swish


def _run(notes, gap: float, dur: float = 0.8, gain: float = 0.55, at: float = 0.0):
    return [(xylo(n, dur), at + i * gap, gain) for i, n in enumerate(notes)]


def _chord(notes, at: float, dur: float = 1.0, gain: float = 0.4):
    return [(marimba(n, dur), at, gain) for n in notes]


def magnet():
    swirl = decay(sine(sweep(1400, 220, 0.8, 3)[::-1], 0.8), 3, 0.2)
    return one_shot((swirl, 0, 0.6), (swish(0.8, 500, 5000, 0.6), 0, 0.5), *_run((86, 90, 93, 98), 0.07, 0.5, 0.45, 0.5),
                    length=1.2, wet=0.22)


def chest_fall():
    whoosh = decay(sine(sweep(1500, 500, 0.85, 2.5), 0.85), 1.5, 0.15)
    return one_shot((whoosh, 0, 0.7), (swish(0.85, 700, 4000, 0.8), 0, 0.3), length=0.9)


def chest_land():
    return one_shot((knock(140, 0.3), 0, 1), (taiko(80, 0.4), 0, 0.6), (woodblock(74), 0.09, 0.5), length=0.45, wet=0.08)


def chest_open():
    rattle = [(woodblock(70 + i * 2), i * 0.055, 0.35 + i * 0.05) for i in range(7)]
    return one_shot(*rattle, (knock(150, 0.3), 0.42, 1), length=0.75, wet=0.12)


def tick():
    return one_shot((woodblock(91), 0, 1), length=0.1)


def reward_common():
    return one_shot(*_run((79, 86), 0.08), length=0.8, wet=0.18)


def reward_rare():
    return one_shot(*_run((79, 83, 86, 91), 0.06), *_chord((67, 74), 0.24), length=1.1, wet=0.2)


def reward_epic():
    return one_shot(*_run((79, 83, 86, 91, 95), 0.05), *_chord((67, 71, 74), 0.28), (horn(55, 0.7), 0.28, 0.3),
                    length=1.4, wet=0.22)


def reward_legendary():
    return one_shot((taiko(80, 0.6), 0, 0.6), *_run((79, 83, 86, 91, 95, 98, 103), 0.065), *_chord((55, 67, 71, 74), 0.5, 1.4),
                    (horn(55, 1.2), 0.5, 0.45), (horn(62, 1.2), 0.5, 0.35), *_run((103, 98, 103), 0.1, 0.7, 0.35, 0.75),
                    length=2.0, wet=0.28, tail=1.4)


def evolve():
    gather = [(xylo(62 + i * 3, 0.25), 0.07 * i, 0.25 + 0.03 * i) for i in range(12)]
    return one_shot(*gather, (swish(0.9, 300, 7000, 0.95), 0, 0.5), (taiko(60, 0.9), 0.9, 1), *_chord((62, 66, 69, 74, 78), 0.9, 1.4),
                    (horn(50, 1.3), 0.9, 0.5), (bell(86, 1.6), 0.9, 0.25), *_run((86, 90, 93, 98, 102), 0.06, 0.8, 0.5, 0.95),
                    length=2.5, wet=0.28, tail=1.4)


def combo():
    return one_shot(*_run((86, 90, 93), 0.055, 0.35, 0.7), (woodblock(95), 0.17, 0.5), length=0.55, wet=0.15)


def milestone():
    fanfare = [(horn(n, d), at, 0.5) for n, at, d in ((62, 0, 0.18), (62, 0.18, 0.14), (69, 0.34, 0.7))]
    return one_shot(*fanfare, *_run((86, 90, 93, 98), 0.06, 0.6, 0.45, 0.34), (taiko(75, 0.6), 0.34, 0.7), length=1.3, wet=0.22)


def ring_warning():
    alarm = [(horn(n, 0.2), 0.2 * i, 0.8) for i, n in enumerate((57, 63, 57, 63, 57, 63))]
    drums = [(taiko(90, 0.3), 0.4 * i, 0.6) for i in range(3)]
    return one_shot(*alarm, *drums, length=1.3, wet=0.12)


def ring_spawn():
    pops = [(knock(200 + (i % 4) * 90, 0.09), 0.012 * i, 0.4) for i in range(16)]
    return one_shot(*pops, (taiko(65, 0.6), 0, 0.8), length=0.55, wet=0.12)


def shrine_charge():
    return one_shot((marimba(74, 0.35), 0, 1), length=0.35, wet=0.2)


def shrine_bless():
    return one_shot((bell(74, 1.8), 0, 0.5), *_run((86, 90, 93, 98, 102), 0.09, 0.8, 0.4, 0.1), *_chord((62, 69, 74), 0.1, 1.4),
                    length=1.8, wet=0.35, tail=1.6)


def shrine_challenge():
    drums = [(taiko(70, 0.5), at, 0.9) for at in (0, 0.22, 0.44)]
    return one_shot(*drums, (horn(50, 0.9), 0.5, 0.6), (horn(56, 0.9), 0.5, 0.5), (bell(50, 1.6), 0.5, 0.3),
                    length=1.7, wet=0.25)


def shrine_spring():
    drops = [(whistle(n, 0.09), 0.08 * i, 0.4) for i, n in enumerate((81, 86, 83, 90, 88, 93))]
    return one_shot(*drops, *_chord((67, 71, 74), 0.15, 1.2), (swish(0.9, 2000, 8000, 0.4), 0, 0.3), length=1.4, wet=0.35)


def challenge_done():
    fanfare = [(horn(n, d), at, 0.45) for n, at, d in ((62, 0, 0.16), (66, 0.16, 0.16), (69, 0.32, 0.16), (74, 0.48, 0.8))]
    return one_shot(*fanfare, *_run((90, 93, 98), 0.07, 0.6, 0.45, 0.48), *_chord((62, 66, 69), 0.48), length=1.4, wet=0.22)


def region():
    return one_shot((marimba(74, 0.8), 0, 0.7), (marimba(81, 0.8), 0.14, 0.6), length=0.9, wet=0.35)


def clock():
    return one_shot((woodblock(76), 0, 1), length=0.14)


def record():
    return one_shot(*_run((86, 90, 93, 98, 93, 98, 102), 0.075, 0.6, 0.55), (bell(86, 1.4), 0.45, 0.25), length=1.4, wet=0.25)


SOUNDS = {
    "magnet": (magnet, -17), "chest_fall": (chest_fall, -22), "chest_land": (chest_land, -16), "chest_open": (chest_open, -16),
    "tick": (tick, -24), "reward_common": (reward_common, -17), "reward_rare": (reward_rare, -16),
    "reward_epic": (reward_epic, -15), "reward_legendary": (reward_legendary, -14), "evolve": (evolve, -13),
    "combo": (combo, -18), "milestone": (milestone, -15), "ring_warning": (ring_warning, -14), "ring_spawn": (ring_spawn, -17),
    "shrine_charge": (shrine_charge, -25), "shrine_bless": (shrine_bless, -16), "shrine_challenge": (shrine_challenge, -15),
    "shrine_spring": (shrine_spring, -17), "challenge_done": (challenge_done, -15), "region": (region, -25),
    "clock": (clock, -20), "record": (record, -15),
}
