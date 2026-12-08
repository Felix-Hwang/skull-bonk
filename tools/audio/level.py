"""Loudness control for sounds that are mixed together in the game."""
import numpy as np

from dsp import SR

CEILING = 10 ** (-2.0 / 20)


def limit(data: np.ndarray, knee: float = 0.55) -> np.ndarray:
    """Soft clip only what rises above the knee, so loudness stays where it was set."""
    level, room = np.abs(data), CEILING - knee
    over = knee + room * np.tanh((level - knee) / room)
    return np.where(level > knee, np.sign(data) * over, data)


def window_rms(data: np.ndarray, seconds: float = 0.1) -> float:
    """Loudest RMS over a sliding window; works for sounds too short for LUFS."""
    size = int(seconds * SR)
    power = np.pad((data ** 2).mean(axis=1), (size, size))
    total = np.concatenate([[0], np.cumsum(power)])
    return float(np.sqrt(max((total[size:] - total[:-size]).max() / size, 1e-12)))


def at_loudness(data: np.ndarray, db: float) -> np.ndarray:
    return limit(data * 10 ** (db / 20) / window_rms(data))
