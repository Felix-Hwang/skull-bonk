"""Looping background atmosphere for each map region."""
import numpy as np

from dsp import SR, band, decay, rng, sine, sweep, times
from instruments import bell, woodblock, xylo
from mix import Canvas

LENGTH = 16.0


def _wind(canvas: Canvas, lo: float, hi: float, gain: float, gusts: int, depth: float) -> None:
    n = len(canvas.data)
    swell = 1 - depth + depth * (0.5 - 0.5 * np.cos(2 * np.pi * gusts * np.arange(n) / n))
    for channel in range(2):
        air = band(rng.standard_normal(n), lo, hi, 2, circular=True)
        canvas.data[:, channel] += air / np.abs(air).max() * swell * gain


def _scatter(canvas: Canvas, count: int, make, gain: float) -> None:
    for i in range(count):
        at = (i + rng.uniform(0.1, 0.9)) * LENGTH / count
        canvas.add(make(i), at, gain * rng.uniform(0.5, 1), rng.uniform(-0.8, 0.8))


def _chirp(i: int) -> np.ndarray:
    base = rng.uniform(2400, 3800)
    notes = Canvas(0.6)
    for k in range(2 + i % 3):
        notes.add(decay(sine(sweep(base * 1.35, base, 0.08, 40), 0.08), 30, 0.01), k * 0.11)
    return notes.data


def _croak(i: int) -> np.ndarray:
    pulses = Canvas(0.35)
    for k in range(5):
        pulses.add(woodblock(48 + i % 3 * 3), k * 0.04)
    return pulses.data


def _bubble(_: int) -> np.ndarray:
    top = rng.uniform(300, 650)
    return decay(sine(sweep(top, top * 0.45, 0.1, 18)[::-1], 0.1), 30, 0.01)


def _chime(_: int) -> np.ndarray:
    notes = Canvas(1.2)
    for k in range(3):
        notes.add(xylo(int(rng.choice([86, 89, 91, 93, 96])), 0.6), k * rng.uniform(0.12, 0.25))
    return notes.data


def plaza():
    canvas = Canvas(LENGTH, loop=True)
    _wind(canvas, 200, 900, 0.18, 2, 0.5)
    _scatter(canvas, 3, _chime, 0.12)
    _scatter(canvas, 3, _chirp, 0.05)
    return canvas.render(0.3, 1.6)


def castle():
    canvas = Canvas(LENGTH, loop=True)
    _wind(canvas, 120, 600, 0.2, 1, 0.4)
    _scatter(canvas, 2, lambda _: bell(62, 3.0), 0.1)
    _scatter(canvas, 5, lambda i: woodblock(94 + i % 2 * 3), 0.07)
    return canvas.render(0.45, 2.4)


def forest():
    canvas = Canvas(LENGTH, loop=True)
    _wind(canvas, 1500, 6000, 0.07, 3, 0.7)
    _scatter(canvas, 11, _chirp, 0.14)
    _scatter(canvas, 2, _chime, 0.06)
    return canvas.render(0.3, 1.8)


def swamp():
    canvas = Canvas(LENGTH, loop=True)
    _wind(canvas, 60, 300, 0.22, 2, 0.5)
    _scatter(canvas, 14, _bubble, 0.18)
    _scatter(canvas, 6, _croak, 0.14)
    return canvas.render(0.25, 1.4)


def highlands():
    canvas = Canvas(LENGTH, loop=True)
    _wind(canvas, 250, 1400, 0.3, 3, 0.8)
    howl = 1 + 0.05 * np.sin(2 * np.pi * 2 * times(LENGTH) / LENGTH)
    swell = (0.5 - 0.5 * np.cos(2 * np.pi * 3 * np.arange(int(LENGTH * SR)) / (LENGTH * SR))) ** 3
    canvas.add(sine(430 * howl, LENGTH) * swell, 0, 0.025)
    _scatter(canvas, 2, lambda _: woodblock(58), 0.08)
    return canvas.render(0.2, 1.6)


REGIONS = {"plaza": plaza, "castle": castle, "forest": forest, "swamp": swamp, "highlands": highlands}
