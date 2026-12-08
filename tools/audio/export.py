"""WAV/MP3 writing and loudness measurement through ffmpeg."""
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

from dsp import SR
from level import limit


def _write_wav(path: Path, data: np.ndarray) -> None:
    with wave.open(str(path), "wb") as out:
        out.setnchannels(data.shape[1])
        out.setsampwidth(2)
        out.setframerate(SR)
        out.writeframes((np.clip(data, -1, 1) * 32767).astype("<i2").tobytes())


def _ffmpeg(*args: str) -> str:
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], check=True,
                          capture_output=True, text=True, errors="replace").stderr


def measure(path: Path) -> tuple[float, float]:
    """(integrated LUFS, true peak dBFS) of an audio file."""
    log = _ffmpeg("-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-")
    summary = log[log.rindex("Summary:"):]
    loudness = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1))
    peak = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary).group(1))
    return loudness, peak


def save_mp3(data: np.ndarray, path: Path, bitrate: str) -> None:
    wav = path.with_suffix(".wav")
    _write_wav(wav, data)
    _ffmpeg("-y", "-i", str(wav), "-map_metadata", "-1", "-fflags", "+bitexact", "-codec:a", "libmp3lame", "-b:a", bitrate, str(path))
    wav.unlink()


def mono(data: np.ndarray) -> np.ndarray:
    return data.mean(axis=1, keepdims=True)


def at_lufs(data: np.ndarray, lufs: float, scratch: Path) -> np.ndarray:
    data = data / np.abs(data).max() * 0.5
    probe = scratch.with_suffix(".probe.wav")
    _write_wav(probe, data)
    current, _ = measure(probe)
    probe.unlink()
    return limit(data * 10 ** ((lufs - current) / 20))
