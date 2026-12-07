"""Flat features painted onto the front of a part: eyes, brows, mouths, buckles."""
import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree


def oval(cx, cz, rx, rz, n=8):
    return [(cx + math.cos(i / n * math.tau) * rx, cz + math.sin(i / n * math.tau) * rz) for i in range(n)]


class Surface:
    def __init__(self, sculptor, *parts):
        self.sculptor = sculptor
        coords, polys = [], []
        for part_coords, part_polys in parts:
            base = len(coords)
            coords += part_coords
            polys += [[base + i for i in loop] for loop in part_polys]
        self.tree = BVHTree.FromPolygons(coords, polys)

    def at(self, x, z, lift=0.0):
        hit = self.tree.ray_cast(Vector((x, -20, z)), Vector((0, 1, 0)))[0]
        y = hit.y if hit else self.tree.find_nearest(Vector((x, -2, z)))[0].y
        return Vector((x, y - lift, z))

    def decal(self, outline, mat, weights, lift=0.008, steps=2):
        cx = sum(p[0] for p in outline) / len(outline)
        cz = sum(p[1] for p in outline) / len(outline)
        split = 2 if len(outline) <= 5 else 1
        edge = [(ax + (bx - ax) * i / split, az + (bz - az) * i / split)
                for (ax, az), (bx, bz) in zip(outline, outline[1:] + outline[:1]) for i in range(split)]
        n = len(edge)
        coords = [self.at(cx, cz, lift)]
        for s in range(1, steps + 1):
            coords += [self.at(cx + (x - cx) * s / steps, cz + (z - cz) * s / steps, lift) for x, z in edge]
        faces = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
        for s in range(steps - 1):
            a, b = 1 + s * n, 1 + (s + 1) * n
            faces += [(a + k, b + k, b + (k + 1) % n, a + (k + 1) % n) for k in range(n)]
        faces = [_facing_front(coords, f) for f in faces]
        return self.sculptor.mesh(coords, faces, [mat] * len(faces), weights, closed=False)

    def spot(self, near, radius, mat, weights, lift=0.012, sides=6):
        """A patch that hugs the surface wherever it faces (cap dots, moss)."""
        centre, normal = self.tree.find_nearest(Vector(near))[:2]
        u = normal.orthogonal().normalized()
        v = normal.cross(u)
        coords = [centre + normal * (lift * 1.3)]
        for k in range(sides):
            a = k / sides * math.tau
            reach = centre + (u * math.cos(a) + v * math.sin(a)) * radius
            point, side_normal = self.tree.find_nearest(reach)[:2]
            coords.append(point + side_normal * lift)
        faces = [(0, 1 + k, 1 + (k + 1) % sides) for k in range(sides)]
        return self.sculptor.mesh(coords, faces, [mat] * sides, weights, closed=False)

    def eyes(self, x, z, rx, rz, mats, weights, lift=0.01):
        """mats = (white, pupil, shine)."""
        white, pupil, shine = mats
        for s in (-1, 1):
            self.decal(oval(s * x, z, rx, rz), white, weights, lift)
            self.decal(oval(s * x * 0.94, z - rz * 0.08, rx * 0.64, rz * 0.7, 6), pupil, weights, lift * 1.9, 1)
            self.decal(oval(s * x * 0.94 - rx * 0.2, z + rz * 0.22, rx * 0.2, rz * 0.2, 4), shine, weights, lift * 2.6, 1)

    def brows(self, inner, outer, mat, weights, thickness, lift=0.012):
        """inner/outer are (x, z) for the +X brow; the other side mirrors it."""
        for s in (-1, 1):
            self.decal([(s * inner[0], inner[1]), (s * outer[0], outer[1]),
                        (s * outer[0], outer[1] + thickness), (s * inner[0], inner[1] + thickness)], mat, weights, lift)


def _facing_front(coords, loop):
    a, b, c = (coords[i] for i in loop[:3])
    return loop if (b - a).cross(c - a).y <= 0 else loop[::-1]
