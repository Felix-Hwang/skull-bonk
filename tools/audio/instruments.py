"""The toy band: pitched instruments and percussion."""
import numpy as np

from dsp import SR, additive, band, decay, hold, hz, noise, rng, saw, sine, sweep, times


def xylo(note: float, dur: float = 0.4) -> np.ndarray:
    body = additive(hz(note), dur, [(1, 1), (3.0, 0.35), (6.2, 0.12)])
    click = band(noise(dur), 2000, 7000)
    return decay(body, 11) + decay(click, 220) * 0.35


def marimba(note: float, dur: float = 0.6) -> np.ndarray:
    return decay(additive(hz(note), dur, [(1, 1), (3.9, 0.18), (9.2, 0.03)]), 7, 0.004)


def pluck(note: float, dur: float = 0.6, damping: float = 0.994) -> np.ndarray:
    """Karplus-Strong string."""
    period = int(round(SR / hz(note)))
    block = band(rng.uniform(-1, 1, period), 0, 3500, 1)
    blocks, last = [block], 0.0
    for _ in range(int(dur * SR) // period + 1):
        shifted = np.concatenate([[last], block[:-1]])
        last = block[-1]
        block = damping * 0.5 * (block + shifted)
        blocks.append(block)
    return hold(np.concatenate(blocks)[: int(dur * SR)], 0.002, 0.04)


def whistle(note: float, dur: float) -> np.ndarray:
    vibrato = 1 + 0.008 * np.sin(2 * np.pi * 5.5 * times(dur))
    tone = sine(hz(note) * vibrato, dur) + band(noise(dur), hz(note) * 0.9, hz(note) * 1.1) * 0.25
    return hold(tone, 0.05, 0.1)


def horn(note: float, dur: float) -> np.ndarray:
    raw = saw(hz(note), dur, 24) + saw(hz(note) * 1.004, dur, 24)
    swell = np.minimum(1, times(dur) / 0.12)
    tone = band(raw, 80, 700) * (1 - swell) + band(raw, 80, 2000) * swell
    return hold(tone, 0.03, 0.15) * 0.5


def bell(note: float, dur: float = 2.0) -> np.ndarray:
    ratios = [(0.5, 0.4), (1, 1), (2.0, 0.45), (2.76, 0.35), (5.4, 0.15)]
    return decay(additive(hz(note), dur, ratios), 2.4)


def kick(punch: float = 1.0) -> np.ndarray:
    return decay(sine(sweep(150, 48, 0.3, 30), 0.3), 12) * punch


def taiko(pitch: float = 80, dur: float = 0.9) -> np.ndarray:
    body = sine(sweep(pitch * 1.9, pitch, dur, 25), dur)
    skin = band(noise(dur), 80, 900)
    return decay(body, 5.5) + decay(skin, 30) * 0.7


def shaker(dur: float = 0.09) -> np.ndarray:
    return decay(band(noise(dur), 4500, 11000), 35, 0.02)


def woodblock(note: float = 84) -> np.ndarray:
    return decay(additive(hz(note), 0.12, [(1, 1), (2.7, 0.3)]), 55, 0.001)
