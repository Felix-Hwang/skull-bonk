"""Small anatomy, armour and stone pieces shared by the monsters."""
import math
import random

from mathutils import Vector


def mirrored(points):
    out = []
    for x, y, z in points:
        out.append((x, y, z))
        if abs(x) > 1e-6:
            out.append((-x, y, z))
    return out


def sheet(S, points, triangles, thickness, front, weights, back=None):
    """A thin two-sided membrane (wings, capes). weights: one entry per point or one for all."""
    n = len(points)
    offset = Vector((0, thickness / 2, 0))
    coords = [Vector(p) - offset for p in points] + [Vector(p) + offset for p in points]
    faces = [tuple(t) for t in triangles] + [tuple(i + n for i in reversed(t)) for t in triangles]
    face_mats = [front] * len(triangles) + [back or front] * len(triangles)
    edges = {(a, b) for t in triangles for a, b in zip(t, tuple(t[1:]) + tuple(t[:1]))}
    rim = sorted((a, b) for a, b in edges if (b, a) not in edges)
    faces += [(b, a, a + n, b + n) for a, b in rim]
    face_mats += [front] * len(rim)
    return S.mesh(coords, faces, face_mats, weights * 2 if isinstance(weights, list) else weights)


def ear(S, side, rim, skin, inside, weights, depth=0.07):
    """A cupped ear with a thick rim. rim is the outline of the +X ear."""
    pts = [Vector((side * x, y, z)) for x, y, z in rim]
    n = len(pts)
    mid = sum(pts, Vector()) / n
    inner = [mid + (p - mid) * 0.66 + Vector((0, depth * 0.3, 0)) for p in pts]
    back = [mid + (p - mid) * 0.8 + Vector((0, depth, 0)) for p in pts]
    faces, face_mats = [], []
    for k in range(n):
        j = (k + 1) % n
        faces += [(k, j, n + j, n + k), (j, k, 2 * n + k, 2 * n + j)]
        face_mats += [skin, skin]
    faces += [tuple(range(n, 2 * n)), tuple(range(2 * n, 3 * n))[::-1]]
    face_mats += [inside, skin]
    return S.mesh(pts + inner + back, faces, face_mats, weights)


def pauldron(S, centre, side, radius, mat, trim, weights):
    c, axis = Vector(centre), Vector((side * 0.55, 0, 0.83))
    rings = [(-0.35, 1.0), (-0.1, 1.12), (0.45, 0.85), (0.75, 0.35)]
    return S.loft([(c + axis * (radius * h), radius * w, radius * w) for h, w in rings], 7, [trim, mat, mat], weights)


def rock(S, centre, radii, mat, weights, seed, moss=None, count=22, jitter=0.17):
    """An irregular boulder; 'moss' colours some of the facets that face the sky."""
    rng = random.Random(seed)
    c = Vector(centre)
    points = []
    for i in range(count):
        z = 1 - 2 * (i + 0.5) / count
        ring, turn = math.sqrt(1 - z * z), i * 2.39996 + seed
        reach = 1 + rng.uniform(-jitter, jitter)
        points.append(c + Vector((math.cos(turn) * ring * radii[0], math.sin(turn) * ring * radii[1], z * radii[2])) * 1.08 * reach)

    def paint(face_centre, _):
        high = (face_centre.z - c.z) / radii[2] > 0.55
        return moss if moss and high and rng.random() < 0.75 else None

    return S.hull(points, mat, weights, paint)


def horn(S, path, radius, mat, weights, sides=5, tip=0.12):
    last = len(path) - 1
    radii = [radius * (1 - (1 - tip) * i / last) for i in range(len(path))]
    return S.loft([(p, r, r) for p, r in zip(path, radii)], sides, mat, weights)
