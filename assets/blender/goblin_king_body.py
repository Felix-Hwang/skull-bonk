"""The king's belly, belt, fur collar and royal cape."""
import math

import sculpt_body
from sculpt import blend
from sculpt_face import Surface
from sculpt_parts import mirrored, sheet


def torso(S, M):
    rings = [((0, 0.0, 0.34), 0.25, 0.21), ((0, 0.0, 0.46), 0.40, 0.33), ((0, 0.0, 0.54), 0.41, 0.34),
             ((0, -0.02, 0.66), 0.45, 0.38), ((0, -0.01, 0.80), 0.45, 0.34), ((0, 0.0, 0.93), 0.47, 0.27),
             ((0, 0.0, 1.02), 0.30, 0.21), ((0, -0.02, 1.08), 0.16, 0.15)]
    mats = [M['belt'], M['belt']] + [M['skin']] * 5
    body = sculpt_body.torso(
        S, rings, mats, split=0.6, soft=0.16, sides=12, twist=True, jitter=0.025, seed=6,
        paint=lambda c: M['belly'] if c.y < -0.24 and abs(c.x) < 0.29 and 0.55 < c.z < 0.86 else None)
    return Surface(S, body)


def belt(S, M, surface):
    y = surface.at(0, 0.5).y
    S.hull(mirrored([(0.14, y - 0.035, 0.575), (0.16, y - 0.035, 0.45), (0.0, y - 0.04, 0.39), (0.0, y - 0.04, 0.595),
                     (0.14, y + 0.03, 0.575), (0.16, y + 0.03, 0.45), (0.0, y + 0.03, 0.39)]), M['gold'], "hips")
    S.hull(mirrored([(0.0, y - 0.085, 0.50), (0.06, y - 0.03, 0.50), (0.0, y - 0.03, 0.56), (0.0, y - 0.03, 0.44)]),
           M['gem'], "hips")
    for x, drop in ((-0.24, 0.19), (-0.085, 0.26), (0.085, 0.25), (0.24, 0.18)):
        front = surface.at(x, 0.45).y
        top = [(x - 0.085, front - 0.02, 0.455), (x + 0.085, front - 0.02, 0.455),
               (x - 0.085, front + 0.04, 0.455), (x + 0.085, front + 0.04, 0.455)]
        S.hull(top + [(x, front - 0.025, 0.455 - drop), (x, front + 0.005, 0.455 - drop)], M['cape'], "hips")
        S.cone((x, front - 0.012, 0.49 - drop), (x, front - 0.015, 0.4 - drop), 0.033, M['gold'], "hips")


def collar(S, M):
    points = []
    for i in range(13):
        a = i / 12 * math.tau
        points.append(((math.sin(a) * 0.32, -math.cos(a) * 0.235 + 0.01, 1.01 + math.cos(a) * -0.025), 0.095, 0.095))
    S.loft(points, 7, M['fur'], "spine", jitter=0.2, seed=17)


def cape(S, M):
    rows = [(1.02, 0.19, 0.40, "spine"), (0.76, 0.37, 0.58, blend("spine", "cape", 0.4)), (0.50, 0.42, 0.66, "cape")]
    points, weights = [], []
    for z, y, half, weight in rows:
        for x in (-half, 0.0, half):
            points.append((x, y, z))
            weights.append(weight)
    hem = [(-0.72, 0.22), (-0.37, 0.34), (0.0, 0.18), (0.37, 0.34), (0.72, 0.22)]
    points += [(x, 0.45, z) for x, z in hem]
    weights += ["cape"] * len(hem)
    triangles = [(0, 3, 1), (1, 3, 4), (1, 4, 2), (2, 4, 5), (3, 6, 4), (4, 6, 7), (4, 7, 5), (5, 7, 8),
                 (6, 9, 10), (6, 10, 7), (7, 10, 11), (7, 11, 12), (7, 12, 8), (8, 12, 13)]
    sheet(S, points, triangles, 0.035, M['cape2'], weights, back=M['cape'])
    border = [(x, 0.45, z) for x, z in hem] + [(x * 0.97, 0.446, z + 0.07) for x, z in hem]
    strip = [t for i in range(4) for t in ((i, i + 5, i + 6), (i, i + 6, i + 1))]
    sheet(S, border, [t[::-1] for t in strip], 0.055, M['gold'], "cape")
    S.hull([(0, 0.50, 0.80), (0.09, 0.42, 0.80), (-0.09, 0.42, 0.80), (0, 0.42, 0.93), (0, 0.43, 0.67), (0, 0.36, 0.80)],
           M['gem'], blend("spine", "cape", 0.4))


def build(S, M):
    belt(S, M, torso(S, M))
    collar(S, M)
    cape(S, M)
