"""The skeleton's own movement, healing and fate."""
from dsp import band, decay, noise, sine, sweep
from instruments import horn, kick, marimba, woodblock, xylo
from mix import one_shot
from sfx_core import knock
from sfx_weapons import swish


def jump_air():
    hop = decay(sine(sweep(820, 420, 0.18, 14)[::-1], 0.18), 11)
    return one_shot((hop, 0, 1), (swish(0.16, 1200, 5000), 0, 0.5), (knock(700, 0.06), 0, 0.3), length=0.2)


def land():
    return one_shot((knock(190, 0.1), 0, 1), (knock(280, 0.08), 0.035, 0.5), length=0.15)


def step():
    return one_shot((woodblock(64), 0, 0.7), (decay(band(noise(0.05), 300, 2000), 90), 0, 0.6), length=0.08)


def splash():
    drop = decay(sine(sweep(900, 350, 0.1, 25)[::-1], 0.1), 30)
    return one_shot((swish(0.2, 1200, 7000, 0.1), 0, 0.9), (drop, 0.02, 0.4), length=0.22)


def pose():
    return one_shot(*[(xylo(n, 0.3), 0.045 * i, 0.5) for i, n in enumerate((88, 95, 100))], length=0.45, wet=0.2)


def heal():
    return one_shot(*[(marimba(n, 0.5), 0.08 * i, 0.7) for i, n in enumerate((69, 74, 78))],
                    (xylo(90, 0.4), 0.24, 0.35), length=0.7, wet=0.2)


def meat():
    bite = decay(band(noise(0.08), 500, 3500), 35)
    return one_shot((bite, 0, 1), (knock(240, 0.08), 0, 0.6), (bite, 0.13, 0.8), (knock(200, 0.08), 0.13, 0.5),
                    (marimba(74, 0.4), 0.26, 0.6), (marimba(81, 0.4), 0.34, 0.6), length=0.75, wet=0.1)


def revive():
    gather = [(knock(180 + 45 * i, 0.1), 0.06 * i, 0.5) for i in range(8)]
    chord = [(marimba(n, 1.1), 0.55, 0.45) for n in (62, 66, 69, 74)]
    rise = [(xylo(n, 0.5), 0.55 + 0.06 * i, 0.5) for i, n in enumerate((81, 86, 90, 93, 98))]
    return one_shot(*gather, *chord, *rise, (horn(62, 0.8), 0.55, 0.35), length=1.7, wet=0.25)


def death():
    fall = [(xylo(n, 0.45), 0.13 * i, 0.6) for i, n in enumerate((86, 81, 77, 74, 69))]
    pile = [(knock(p, 0.15), at, 0.7) for p, at in ((260, 0.7), (380, 0.79), (200, 0.9), (330, 1.04), (150, 1.12))]
    return one_shot(*fall, *pile, (kick(), 1.12, 0.8), length=1.5, wet=0.15)


def heartbeat():
    return one_shot((kick(), 0, 1), (kick(), 0.19, 0.65), length=0.5)


SOUNDS = {
    "jump_air": (jump_air, -22), "land": (land, -22), "step": (step, -31), "splash": (splash, -25), "pose": (pose, -23),
    "heal": (heal, -19), "meat": (meat, -18), "revive": (revive, -13), "death": (death, -14), "heartbeat": (heartbeat, -17),
}
