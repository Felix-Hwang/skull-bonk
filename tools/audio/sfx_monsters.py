"""Monster deaths, attacks, warnings and the boss."""
import numpy as np

from dsp import band, decay, drive, noise, sine, sweep, times
from instruments import horn, taiko, whistle, woodblock, xylo
from mix import one_shot
from sfx_core import knock
from sfx_weapons import rumble, swish


def die_jelly():
    squish = decay(sine(sweep(520, 110, 0.16, 22), 0.16), 18)
    pop = decay(sine(sweep(500, 180, 0.07, 30)[::-1], 0.07), 35)
    return one_shot((squish, 0, 1), (pop, 0.07, 0.6), (swish(0.1, 500, 2500, 0.1), 0, 0.3), length=0.18)


def die_bone():
    rattle = [(knock(p, 0.1), at, g) for p, at, g in ((420, 0, 1), (560, 0.04, 0.6), (340, 0.085, 0.45))]
    return one_shot(*rattle, length=0.2)


def die_stone():
    return one_shot((knock(120, 0.2), 0, 1), (rumble(0.3, 1100, 12), 0, 0.8), (knock(200, 0.1), 0.09, 0.4), length=0.32)


def die_smoke():
    return one_shot((swish(0.25, 300, 2000, 0.15), 0, 1), (woodblock(60), 0, 0.4), length=0.27)


def die_soul():
    wail = decay(sine(sweep(900, 380, 0.35, 6), 0.35), 8, 0.04)
    return one_shot((wail, 0, 0.8), (swish(0.3, 2500, 8000, 0.4), 0, 0.4), length=0.4, wet=0.25)


def die_elite():
    fall = [(xylo(n, 0.35), 0.06 + 0.055 * i, 0.45) for i, n in enumerate((93, 89, 86, 81))]
    return one_shot((knock(160, 0.3), 0, 1), (taiko(70, 0.5), 0, 0.7), *fall, length=0.65, wet=0.18)


def zombie_revive():
    pitch = sweep(190, 80, 0.5, 5)[::-1] * (1 + 0.06 * np.sin(2 * np.pi * 9 * times(0.5)))
    groan = decay(band(drive(sine(pitch, 0.5), 5), 100, 1200), 5, 0.15)
    return one_shot((groan, 0, 1), (knock(300, 0.08), 0.4, 0.4), length=0.55)


def spores():
    puffs = [(swish(0.2, 800, 4000, 0.2), 0, 0.9), (swish(0.3, 600, 3000, 0.4), 0.1, 0.6)]
    return one_shot(*puffs, length=0.45)


def shot_head():
    return one_shot((swish(0.3, 150, 1200, 0.3), 0, 1), (knock(220, 0.12), 0, 0.7), length=0.32)


def shot_wisp():
    tone = decay(sine(sweep(520, 760, 0.25, 9) * (1 + 0.04 * np.sin(2 * np.pi * 14 * times(0.25))), 0.25), 9, 0.03)
    return one_shot((tone, 0, 1), length=0.28, wet=0.25)


def warn():
    return one_shot((woodblock(79), 0, 1), (woodblock(79), 0.11, 1), length=0.25)


def dash():
    return one_shot((swish(0.28, 300, 2400, 0.2), 0, 1), (knock(200, 0.1), 0, 0.4), length=0.3)


def golem_slam():
    boom = decay(drive(sine(sweep(120, 40, 0.5, 10), 0.5), 2), 8)
    return one_shot((boom, 0, 1), (rumble(0.55, 900, 8), 0.01, 0.8), (knock(110, 0.2), 0, 0.5), length=0.6, wet=0.08)


def boss_windup():
    swell = horn(38, 0.55) * np.linspace(0.2, 1, len(horn(38, 0.55)))
    creak = [(woodblock(62 + i * 3), 0.09 * i, 0.35 + 0.08 * i) for i in range(6)]
    return one_shot((swell, 0, 1), *creak, length=0.62)


def boss_summon():
    call = [(horn(n, 0.55), at, 0.7) for n, at in ((50, 0), (56, 0.18), (50, 0.36))]
    rise = [(knock(150 + 50 * i, 0.1), 0.45 + 0.05 * i, 0.45) for i in range(7)]
    return one_shot(*call, *rise, length=1.0, wet=0.18)


def boss_death():
    collapse = [(knock(520 - i * 28, 0.2), 0.1 * i + 0.003 * i * i, 0.7) for i in range(13)]
    fall = [(xylo(98 - i * 3, 0.4), 0.2 + 0.09 * i, 0.35) for i in range(10)]
    wail = horn(38, 1.2) * np.linspace(1, 0.2, len(horn(38, 1.2)))
    boom = decay(drive(sine(sweep(120, 32, 1.1, 5), 1.1), 2.5), 3.5)
    return one_shot((wail, 0, 0.6), *collapse, *fall, (boom, 1.55, 1), (taiko(50, 1.0), 1.55, 0.9),
                    (rumble(0.9, 1500, 5), 1.55, 0.6), length=2.7, wet=0.22, tail=1.2)


def treasure():
    giggle = [(xylo(n, 0.2), 0.07 * i, 0.6) for i, n in enumerate((91, 95, 91, 98, 95, 103))]
    return one_shot(*giggle, length=0.65, wet=0.18)


def treasure_flee():
    away = [(whistle(n, 0.12), 0.09 * i, 0.7 - 0.15 * i) for i, n in enumerate((88, 93, 100))]
    return one_shot(*away, (swish(0.3, 800, 5000), 0.1, 0.4), length=0.45, wet=0.2)


SOUNDS = {
    "die_jelly": (die_jelly, -21), "die_bone": (die_bone, -21), "die_stone": (die_stone, -20), "die_smoke": (die_smoke, -22),
    "die_soul": (die_soul, -22), "die_elite": (die_elite, -16), "zombie_revive": (zombie_revive, -21), "spores": (spores, -23),
    "shot_head": (shot_head, -20), "shot_wisp": (shot_wisp, -22), "warn": (warn, -20), "dash": (dash, -21),
    "golem_slam": (golem_slam, -16), "boss_windup": (boss_windup, -17), "boss_summon": (boss_summon, -16),
    "boss_death": (boss_death, -12), "treasure": (treasure, -17), "treasure_flee": (treasure_flee, -20),
}
