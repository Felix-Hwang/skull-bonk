"""The king's head: heavy hinged jaw with tusks, glowing eyes, ringed ears and a crown."""
import math

from sculpt_face import Surface
from sculpt_parts import ear, mirrored

Z = 1.30


def skull(S, M):
    cranium = S.hull(mirrored([
        (0.0, -0.06, Z + 0.29), (0.17, -0.09, Z + 0.26), (0.15, 0.12, Z + 0.25), (0.0, 0.19, Z + 0.24),
        (0.28, -0.14, Z + 0.15), (0.12, -0.31, Z + 0.15), (0.32, 0.03, Z + 0.13), (0.22, 0.19, Z + 0.12), (0.0, 0.27, Z + 0.11),
        (0.34, -0.1, Z), (0.16, -0.33, Z + 0.035), (0.0, -0.35, Z + 0.05), (0.29, 0.14, Z - 0.03), (0.0, 0.26, Z - 0.05),
        (0.30, -0.19, Z - 0.11), (0.15, -0.34, Z - 0.1), (0.0, -0.35, Z - 0.09), (0.2, 0.11, Z - 0.17), (0.0, 0.14, Z - 0.2),
        (0.18, -0.12, Z - 0.14)]), M['skin'], "head")
    S.hull(mirrored([(0.17, -0.28, Z - 0.1), (0.17, -0.05, Z - 0.1), (0.13, -0.27, Z - 0.19), (0.13, -0.06, Z - 0.19)]),
           M['dark'], "head")
    return cranium


def jaw(S, M):
    return S.hull(mirrored([
        (0.28, -0.20, Z - 0.13), (0.19, -0.38, Z - 0.14), (0.0, -0.41, Z - 0.14), (0.27, -0.1, Z - 0.19),
        (0.2, -0.36, Z - 0.26), (0.0, -0.39, Z - 0.29), (0.18, -0.06, Z - 0.23), (0.0, -0.1, Z - 0.28)]), M['skin2'], "jaw")


def face(S, M, surface):
    surface.eyes(0.14, Z + 0.025, 0.066, 0.06, (M['sclera'], M['eye'], M['shine']), "head")
    surface.brows((0.04, Z + 0.068), (0.25, Z + 0.125), M['dark'], "head", 0.045, 0.018)
    surface.decal([(-0.17, Z - 0.09), (0.0, Z - 0.075), (0.17, Z - 0.09), (0.14, Z - 0.125), (-0.14, Z - 0.125)],
                  M['dark'], "head", 0.008, 1)
    front = surface.at(0, Z - 0.03).y
    S.hull(mirrored([(0.0, front - 0.12, Z - 0.05), (0.045, front + 0.02, Z + 0.035), (0.085, front + 0.01, Z - 0.07),
                     (0.0, front - 0.065, Z - 0.095), (0.0, front + 0.01, Z + 0.06)]), M['skin2'], "head")
    for s in (1, -1):
        S.cone((s * 0.14, -0.375, Z - 0.16), (s * 0.17, -0.41, Z + 0.0), 0.042, M['tooth'], "jaw", sides=5)
        S.cone((s * 0.06, -0.34, Z - 0.085), (s * 0.06, -0.37, Z - 0.145), 0.024, M['tooth'], "head")


def ears(S, M):
    rim = [(0.27, -0.04, Z - 0.09), (0.29, -0.02, Z + 0.09), (0.50, 0.0, Z + 0.12), (0.72, 0.05, Z + 0.14),
           (0.58, 0.01, Z - 0.02), (0.43, -0.02, Z - 0.09)]
    for s, n in ((1, "L"), (-1, "R")):
        ear(S, s, rim, M['skin'], M['ear'], f"ear.{n}", 0.075)
        ring = []
        for i in range(9):
            a = i / 8 * math.tau
            ring.append(((s * (0.52 + math.sin(a) * 0.055), 0.0, Z - 0.07 - math.cos(a) * 0.07), 0.015, 0.015))
        S.loft(ring, 5, M['gold'], f"ear.{n}")


def crown(S, M):
    band = [((0, -0.02, Z + 0.20), 0.285, 0.265), ((0, -0.02, Z + 0.245), 0.275, 0.255), ((0, -0.02, Z + 0.30), 0.245, 0.23)]
    ring = S.loft(band, 11, M['gold'], "head")
    for i in range(7):
        a = i / 7 * math.tau - math.pi / 2
        x, y = math.cos(a) * 0.23, -0.02 + math.sin(a) * 0.215
        S.cone((x, y, Z + 0.27), (x * 1.18, -0.02 + (y + 0.02) * 1.18, Z + (0.50 if i % 2 == 0 else 0.43)), 0.065, M['gold'], "head")
    surface = Surface(S, ring)
    for x, size in ((0.0, 0.045), (-0.15, 0.03), (0.15, 0.03)):
        front = surface.at(x, Z + 0.245).y
        S.hull([(x, front - size, Z + 0.245), (x + size, front, Z + 0.245), (x - size, front, Z + 0.245),
                (x, front, Z + 0.245 + size), (x, front, Z + 0.245 - size), (x, front + 0.03, Z + 0.245)], M['gem'], "head")


def build(S, M):
    face(S, M, Surface(S, skull(S, M), jaw(S, M)))
    ears(S, M)
    crown(S, M)
