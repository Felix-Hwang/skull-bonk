"""Signal primitives: oscillators, envelopes, filters and reverb."""
import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def times(dur: float) -> np.ndarray:
    return np.arange(int(dur * SR)) / SR


def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def sweep(f0: float, f1: float, dur: float, rate: float = 20.0) -> np.ndarray:
    return f1 + (f0 - f1) * np.exp(-times(dur) * rate)


def phase(freq, dur: float) -> np.ndarray:
    f = np.broadcast_to(freq, times(dur).shape)
    return 2 * np.pi * np.cumsum(f) / SR


def sine(freq, dur: float) -> np.ndarray:
    return np.sin(phase(freq, dur))


def additive(freq, dur: float, partials) -> np.ndarray:
    p, out = phase(freq, dur), np.zeros(len(times(dur)))
    top = float(np.max(freq))
    for ratio, amp in partials:
        if ratio * top < SR / 2.2:
            out += amp * np.sin(p * ratio)
    return out


def saw(freq, dur: float, harmonics: int = 30) -> np.ndarray:
    return additive(freq, dur, [(k, 0.6 / k) for k in range(1, harmonics + 1)])


def noise(dur: float) -> np.ndarray:
    return rng.uniform(-1, 1, len(times(dur)))


def decay(x: np.ndarray, rate: float, attack: float = 0.002) -> np.ndarray:
    t = np.arange(len(x)) / SR
    env = np.exp(-t * rate) * np.minimum(1, t / attack)
    return x * env * np.minimum(1, (len(x) / SR - t) / 0.005)


def hold(x: np.ndarray, attack: float = 0.01, release: float = 0.05) -> np.ndarray:
    t = np.arange(len(x)) / SR
    return x * np.minimum(1, t / attack) * np.clip((len(x) / SR - t) / release, 0, 1)


def band(x: np.ndarray, lo: float = 0, hi: float = 0, order: int = 3, circular: bool = False) -> np.ndarray:
    """Band-pass. Circular mode filters a loop without breaking its seam."""
    n = len(x) if circular else len(x) + SR // 10
    f = np.fft.rfftfreq(n, 1 / SR)
    h = np.ones_like(f)
    if hi:
        h /= np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        ratio = (f / lo) ** order
        h *= ratio / np.sqrt(1 + ratio ** 2)
    return np.fft.irfft(np.fft.rfft(x, n) * h, n)[: len(x)]


def drive(x: np.ndarray, amount: float) -> np.ndarray:
    return np.tanh(x * amount) / np.tanh(amount)


def _impulse(seconds: float, tone: float) -> np.ndarray:
    t = times(seconds)
    ir = band(rng.standard_normal(len(t)) * np.exp(-t * 6.9 / seconds), 200, tone, 1)
    ir[: SR // 100] = 0
    return ir / np.sqrt(np.sum(ir ** 2))


def reverb(x: np.ndarray, wet: float, seconds: float = 1.2, tone: float = 5000, circular: bool = False) -> np.ndarray:
    """Stereo reverb over an (n, 2) buffer. Circular mode keeps loops seamless."""
    tail = 0 if circular else int(seconds * SR)
    n = len(x) + tail
    out = np.zeros((n, 2))
    out[: len(x)] = x
    for ch in range(2):
        ir = _impulse(seconds, tone)
        size = n if circular else n + len(ir)
        out[:, ch] += wet * np.fft.irfft(np.fft.rfft(out[:, ch], size) * np.fft.rfft(ir, size), size)[:n]
    return out
