"""Weapon volleys, impacts and shields."""
import numpy as np

from dsp import additive, band, decay, drive, noise, sine, sweep, times
from instruments import marimba, taiko, woodblock, xylo
from mix import one_shot
from sfx_core import knock


def swish(dur: float, lo: float, hi: float, attack: float = 0.3) -> np.ndarray:
    return decay(band(noise(dur), lo, hi), 5 / dur, dur * attack)


def rumble(dur: float, top: float = 1400, rate: float = 7) -> np.ndarray:
    return decay(band(noise(dur), 80, top), rate)


def bone_throw():
    return one_shot((swish(0.14, 900, 4000), 0, 0.8), (knock(520, 0.08), 0, 0.5), length=0.16)


def shockwave():
    thump = decay(sine(sweep(160, 45, 0.45, 12), 0.45), 8)
    return one_shot((thump, 0, 1), (swish(0.4, 200, 2200, 0.2), 0, 0.7), length=0.5, wet=0.08)


def orbs():
    return one_shot((knock(260, 0.1), 0, 0.8), (swish(0.12, 500, 1800), 0, 0.5), length=0.14)


def boomerang():
    flutter = 0.55 + 0.45 * np.sin(2 * np.pi * 22 * times(0.4))
    return one_shot((swish(0.4, 400, 2600, 0.25) * flutter, 0, 1), length=0.42)


def catch():
    return one_shot((knock(480, 0.1), 0, 1), length=0.12)


def lightning():
    crackle = [(decay(band(noise(0.05), 2000, 9000), 90), at, g) for at, g in ((0, 1), (0.035, 0.6), (0.08, 0.8), (0.12, 0.4))]
    zap = decay(drive(sine(sweep(1900, 140, 0.22, 18), 0.22), 5), 14)
    return one_shot(*crackle, (zap, 0, 0.6), length=0.28, wet=0.08)


def bomb_throw():
    fuse = decay(band(noise(0.3), 5000, 11000), 6, 0.02)
    lob = decay(sine(sweep(700, 350, 0.25, 8)[::-1], 0.25), 7, 0.03)
    return one_shot((fuse, 0, 0.5), (lob, 0, 0.6), length=0.32)


def explosion():
    boom = decay(drive(sine(sweep(170, 40, 0.5, 14), 0.5), 3), 8)
    bits = [(knock(200 + 90 * i, 0.12), 0.05 + 0.035 * i, 0.3) for i in range(4)]
    return one_shot((boom, 0, 1), (rumble(0.55, 2200, 9), 0, 0.8), *bits, length=0.65, wet=0.12)


def aura():
    tone = decay(additive(98, 0.4, [(1, 1), (2.02, 0.4), (3.01, 0.2)]), 7, 0.12)
    return one_shot((tone, 0, 1), length=0.42)


def spikes():
    rattle = [(knock(240 + 80 * i, 0.09), 0.022 * i, 0.5 + 0.1 * i) for i in range(5)]
    return one_shot(*rattle, (swish(0.15, 300, 2000, 0.1), 0, 0.5), length=0.24)


def lance():
    ghost = decay(additive(sweep(880, 420, 0.35, 7)[::-1], 0.35, [(1, 1), (1.5, 0.4)]), 7, 0.06)
    return one_shot((ghost, 0, 0.7), (swish(0.35, 1500, 7000), 0, 0.5), length=0.4, wet=0.2)


def hit_zap():
    return one_shot((decay(drive(sine(sweep(900, 200, 0.09, 35), 0.09), 6), 30), 0, 0.8),
                    (decay(band(noise(0.06), 3000, 9000), 70), 0, 0.7), length=0.1)


def hit_spirit():
    return one_shot((marimba(86, 0.2), 0, 0.7), (swish(0.12, 2000, 8000, 0.1), 0, 0.5), length=0.2)


def hit_soft():
    return one_shot((woodblock(67), 0, 0.8), (knock(180, 0.07), 0, 0.5), length=0.1)


def hit_boss():
    return one_shot((knock(150, 0.22), 0, 1), (taiko(95, 0.3), 0, 0.6), length=0.3)


def freeze():
    shards = [(xylo(n, 0.25), 0.025 * i, 0.4) for i, n in enumerate((103, 98, 106, 100))]
    return one_shot(*shards, length=0.36, wet=0.15)


def shield_up():
    return one_shot((marimba(69, 0.5), 0, 0.7), (marimba(76, 0.5), 0.07, 0.7), (xylo(93, 0.4), 0.14, 0.4), length=0.65, wet=0.2)


def shield_break():
    shards = [(xylo(n, 0.2), 0.015 * i, 0.4) for i, n in enumerate((96, 91, 99, 87, 94))]
    return one_shot((knock(200, 0.2), 0, 1), (swish(0.2, 3000, 9000, 0.05), 0, 0.7), *shards, length=0.35, wet=0.12)


SOUNDS = {
    "bone_throw": (bone_throw, -24), "shockwave": (shockwave, -18), "orbs": (orbs, -24), "boomerang": (boomerang, -22),
    "catch": (catch, -24), "lightning": (lightning, -19), "bomb_throw": (bomb_throw, -23), "explosion": (explosion, -15),
    "aura": (aura, -28), "spikes": (spikes, -20), "lance": (lance, -21), "hit_zap": (hit_zap, -20),
    "hit_spirit": (hit_spirit, -20), "hit_soft": (hit_soft, -22), "hit_boss": (hit_boss, -16), "freeze": (freeze, -22),
    "shield_up": (shield_up, -19), "shield_break": (shield_break, -15),
}
