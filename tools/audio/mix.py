"""Placing sounds on a timeline."""
import numpy as np

from dsp import SR, reverb

NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(name: str) -> int:
    step, rest = NAMES[name[0]], name[1:]
    if rest[0] in "#b":
        step, rest = step + (1 if rest[0] == "#" else -1), rest[1:]
    return 12 * (int(rest) + 1) + step


def phrase(text: str):
    """'D5:1 r:.5 F5:.5' -> (beat offset, midi note, beat length)."""
    beat = 0.0
    for token in text.split():
        name, length = token.split(":")
        if name != "r":
            yield beat, midi(name), float(length)
        beat += float(length)


class Canvas:
    def __init__(self, seconds: float, loop: bool = False):
        self.data = np.zeros((int(round(seconds * SR)), 2))
        self.loop = loop

    def add(self, sound: np.ndarray, at: float, gain: float = 1.0, pan: float = 0.0) -> None:
        if sound.ndim == 1:
            angle = (pan + 1) * np.pi / 4
            sound = np.column_stack([sound * np.cos(angle), sound * np.sin(angle)]) * np.sqrt(2)
        start, n = int(round(at * SR)), len(self.data)
        if self.loop:
            np.add.at(self.data, (start + np.arange(len(sound))) % n, sound * gain)
        elif start < n:
            end = min(n, start + len(sound))
            self.data[start:end] += sound[: end - start] * gain

    def render(self, wet: float = 0.0, seconds: float = 1.2) -> np.ndarray:
        return reverb(self.data, wet, seconds, circular=self.loop) if wet else self.data


def one_shot(*layers, length: float, wet: float = 0.0, tail: float = 0.8) -> np.ndarray:
    """layers: (sound, at seconds, gain)."""
    canvas = Canvas(length)
    for sound, at, gain in layers:
        canvas.add(sound, at, gain)
    return canvas.render(wet, tail)
