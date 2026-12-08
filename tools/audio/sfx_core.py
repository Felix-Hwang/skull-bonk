"""Hits, level-up, boss and jump: hollow wood knocks and xylophone sparkles."""
import numpy as np

from dsp import additive, band, decay, drive, noise, sine, sweep
from instruments import horn, marimba, taiko, woodblock, xylo
from mix import one_shot


def knock(pitch: float = 330, dur: float = 0.18) -> np.ndarray:
    body = additive(sweep(pitch * 1.7, pitch, dur, 70), dur, [(1, 1), (2.76, 0.35)])
    return decay(body, 28, 0.001) + decay(band(noise(dur), 1500, 6000), 180) * 0.4


def hit():
    return one_shot((knock(), 0, 1), length=0.2)


def crit():
    return one_shot((knock(220, 0.25), 0, 1), (knock(660), 0.015, 0.5), (xylo(96), 0.03, 0.35),
                    (decay(sine(sweep(180, 60, 0.2), 0.2), 16), 0, 0.7), length=0.5, wet=0.1)


def gem():
    return one_shot((xylo(81, 0.2), 0, 1), (xylo(93, 0.15), 0.02, 0.25), length=0.22)


def levelup():
    run = [(xylo(n), i * 0.07, 0.7) for i, n in enumerate((74, 78, 81, 86, 90))]
    chord = [(marimba(n, 0.9), 0.38, 0.4) for n in (62, 66, 69, 74)]
    return one_shot(*run, *chord, (xylo(98, 0.6), 0.38, 0.5), length=1.3, wet=0.18)


def hurt():
    wobble = decay(sine(sweep(420, 140, 0.3, 9), 0.3), 9)
    return one_shot((knock(180), 0, 0.9), (wobble, 0.01, 0.7), (knock(260), 0.08, 0.4), length=0.4)


def boss_arrive():
    drums = [(taiko(65), at, 1) for at in (0, 0.42, 0.84)]
    brass = [(horn(38, 1.1), 1.1, 0.8), (horn(44, 1.1), 1.1, 0.6), (horn(50, 1.1), 1.1, 0.4)]
    fall = [(xylo(86 - i * 3), 0.9 + i * 0.045, 0.3) for i in range(6)]
    return one_shot(*drums, *fall, *brass, length=2.4, wet=0.2)


def boss_slam():
    boom = decay(drive(sine(sweep(130, 36, 0.8, 9), 0.8), 2.5), 5)
    bones = [(knock(150 + 70 * i), 0.03 + i * 0.04, 0.35) for i in range(5)]
    return one_shot((boom, 0, 1), (taiko(55), 0, 0.8), *bones, length=1.0, wet=0.12)


def ui_click():
    return one_shot((woodblock(86), 0, 1), length=0.13)


def jump():
    return one_shot((decay(sine(sweep(560, 260, 0.2, 14)[::-1], 0.2), 10), 0, 1), (knock(500, 0.08), 0, 0.3), length=0.22)


SOUNDS = {
    "hit": (hit, -17), "crit": (crit, -15), "gem": (gem, -19), "levelup": (levelup, -15), "hurt": (hurt, -15),
    "boss_arrive": (boss_arrive, -13), "boss_slam": (boss_slam, -13), "ui_click": (ui_click, -23), "jump": (jump, -22),
}
