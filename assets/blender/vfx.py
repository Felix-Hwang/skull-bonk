"""Effect meshes for the game, exported to fx.glb.

Glow shells carry their shading in UVs: u = how white-hot a vertex is, v = how opaque. The game tints them.
Solid pieces (debris, fangs, chest) use vertex colors and are lit like the rest of the world."""
import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import builders
import lib

TAU = math.pi * 2
PREFIX = "fx_"


class Shell:
    """Collects polygons whose corners are (position, hot, alpha)."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    def face(self, *corners):
        verts = [self.bm.verts.new(c[0]) for c in corners]
        f = self.bm.faces.new(verts)
        for loop, (_, hot, alpha) in zip(f.loops, corners):
            loop[self.uv].uv = (hot, alpha)

    def strip(self, rows):
        """rows: equally long lists of corners; neighbouring rows are bridged with quads."""
        for a, b in zip(rows, rows[1:]):
            for i in range(len(a) - 1):
                self.face(a[i], a[i + 1], b[i + 1], b[i])

    def to_object(self, name, coll):
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        return ob


def polar(angle, radius, z=0.0):
    """Angle 0 points forward in the game (Blender -Y)."""
    return Vector((math.sin(angle) * radius, -math.cos(angle) * radius, z))


def arc(radius, z, hot, alpha, a0, a1, segs):
    out = []
    for i in range(segs + 1):
        t = i / segs
        out.append((polar(a0 + (a1 - a0) * t, radius(t) if callable(radius) else radius, z(t) if callable(z) else z),
                    hot(t) if callable(hot) else hot, alpha(t) if callable(alpha) else alpha))
    return out


def crescent(s):
    a0, a1, segs = -1.35, 1.35, 18
    belly = lambda t: math.sin(math.pi * t)
    s.strip([
        arc(lambda t: 1 - 0.5 * belly(t), 0.0, 0.0, 0.0, a0, a1, segs),
        arc(lambda t: 1 - 0.18 * belly(t), lambda t: 0.1 * belly(t), 0.15, lambda t: 0.75 * belly(t), a0, a1, segs),
        arc(1.0, 0.02, 1.0, lambda t: belly(t), a0, a1, segs),
        arc(lambda t: 1 + 0.05 * belly(t), 0.0, 0.6, 0.0, a0, a1, segs),
    ])


def crown(s):
    rng = random.Random(3)
    n = 22
    for i in range(n):
        a, step = i / n * TAU, TAU / n
        h = 0.22 + rng.random() * 0.34
        left, right = (polar(a, 1.0), 0.25, 0.8), (polar(a + step, 1.0), 0.25, 0.8)
        tip = (polar(a + step * (0.3 + rng.random() * 0.4), 1.08 + h * 0.15, h), 0.85, 0.15)
        s.face(left, right, tip)
        s.face((polar(a, 0.68), 0.0, 0.0), (polar(a + step, 0.68), 0.0, 0.0), right, left)


def dome(s):
    rng = random.Random(5)
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=2, radius=1.0)
    for f in tmp.faces:
        if f.calc_center_median().z < -0.02:
            continue
        shade = 0.5 + rng.random() * 0.5
        s.face(*[(Vector((v.co.x, v.co.y, max(0.0, v.co.z))), 0.0, (1 - max(0.0, v.co.z)) ** 1.5 * shade) for v in f.verts])
    tmp.free()


def burst(s):
    rng = random.Random(11)
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=0.38)
    for f in tmp.faces:
        base = [v.co.copy() for v in f.verts]
        tip = f.calc_center_median().normalized() * (0.75 + rng.random() * 0.45)
        for i in range(3):
            s.face((base[i], 0.7, 0.85), (base[(i + 1) % 3], 0.7, 0.85), (tip, 0.0, 0.0))
    tmp.free()


def spear(s):
    """A spirit lance pointing forward: bright diamond head, two swept fins and a fading tail."""
    tip = (Vector((0, -1.1, 0)), 1.0, 1.0)
    ring = [Vector((0.16, -0.45, 0)), Vector((0, -0.45, 0.16)), Vector((-0.16, -0.45, 0)), Vector((0, -0.45, -0.16))]
    tail = (Vector((0, 1.3, 0)), 0.0, 0.0)
    for i in range(4):
        a, b = (ring[i], 0.55, 0.9), (ring[(i + 1) % 4], 0.55, 0.9)
        s.face(tip, a, b)
        s.face(b, a, tail)
    for side in (1, -1):
        s.face((Vector((side * 0.1, -0.5, 0)), 0.5, 0.9), (Vector((side * 0.55, 0.15, 0)), 0.1, 0.45),
               (Vector((side * 0.08, 0.05, 0)), 0.3, 0.6))
        s.face((Vector((side * 0.55, 0.15, 0)), 0.1, 0.45), (Vector((side * 0.34, 0.7, 0)), 0.0, 0.0),
               (Vector((side * 0.08, 0.05, 0)), 0.3, 0.6))


def swirl(s):
    segs = 20
    for k in range(3):
        rows = [[], [], []]
        for i in range(segs + 1):
            t = i / segs
            a = k / 3 * TAU + t * 3.6
            r = 1.0 - 0.45 * t
            fade = math.sin(math.pi * t) ** 0.7
            rows[0].append((polar(a, r * 0.86, t - 0.02), 0.0, 0.0))
            rows[1].append((polar(a, r, t + 0.03), 0.7, fade))
            rows[2].append((polar(a, r * 1.06, t + 0.1), 0.0, 0.0))
        s.strip(rows)


def band(s, r0, r1, hot, alpha, segs=40):
    s.strip([arc(r0, 0.0, hot, alpha, 0, TAU, segs), arc(r1, 0.0, hot, alpha, 0, TAU, segs)])


def stroke(s, a, b, width, hot, alpha):
    side = (b - a).normalized().cross(Vector((0, 0, 1))) * width / 2
    s.face((a - side, hot, alpha), (a + side, hot, alpha), (b + side, hot, alpha), (b - side, hot, alpha))


def sigil(s):
    band(s, 0.94, 1.0, 0.5, 1.0)
    band(s, 0.76, 0.79, 0.2, 0.8)
    band(s, 0.3, 0.34, 0.3, 0.7, 24)
    star = [polar(i / 6 * TAU, 0.76) for i in range(6)]
    for i in range(6):
        stroke(s, star[i], star[(i + 2) % 6], 0.028, 0.15, 0.7)
    for i in range(12):
        a = (i + 0.5) / 12 * TAU
        s.face((polar(a, 0.81), 0.4, 0.9), (polar(a - 0.07, 0.865), 0.4, 0.9),
               (polar(a, 0.925), 1.0, 1.0), (polar(a + 0.07, 0.865), 0.4, 0.9))
    for i in range(6):
        a = (i + 0.5) / 6 * TAU
        s.face((polar(a, 0.4), 0.8, 0.9), (polar(a - 0.09, 0.5), 0.0, 0.5),
               (polar(a, 0.62), 0.8, 0.9), (polar(a + 0.09, 0.5), 0.0, 0.5))


def column(s):
    rng = random.Random(17)
    n = 9
    for i in range(n):
        a = i / n * TAU + rng.random() * 0.3
        r, h, w = 0.62 + rng.random() * 0.38, 0.55 + rng.random() * 0.45, 0.16 + rng.random() * 0.14
        s.face((polar(a - w, r), 0.1, 0.75), (polar(a + w, r), 0.1, 0.75), (polar(a, r * 0.85, h), 0.0, 0.0))
    inner = lambda z, hot, alpha: arc(0.32 if z == 0 else 0.2, z, hot, alpha, 0, TAU, 10)
    s.strip([inner(0, 0.8, 0.7), inner(1.0, 0.0, 0.0)])


def rays(s):
    rng = random.Random(23)
    n = 14
    for i in range(n):
        a = i / n * TAU + rng.random() * 0.25
        length = 0.55 + rng.random() * 0.45
        w = 0.07 + rng.random() * 0.07
        s.face((polar(a - w, 0.18), 0.8, 0.9), (polar(a, length), 0.0, 0.0), (polar(a + w, 0.18), 0.8, 0.9))


def wisp(s):
    """A rising soul: a round head with two hollow eyes and a flickering tail below it."""
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=2, radius=0.5)
    for f in tmp.faces:
        c = f.calc_center_median()
        if c.y > 0.12:
            continue
        eye = c.y < -0.28 and 0.03 < abs(c.x) < 0.34 and -0.1 < c.z < 0.24
        s.face(*[(v.co.copy(), 0.0 if eye else 0.15 + max(0.0, v.co.z), 0.0 if eye else 0.9) for v in f.verts])
    tmp.free()
    n = 8
    for i in range(n):
        a, step = i / n * TAU, TAU / n
        end = polar(a + step / 2 + 0.5, 0.12, -0.9 - (i % 3) * 0.22)
        s.face((polar(a, 0.42, -0.22), 0.3, 0.7), (end, 0.0, 0.0), (polar(a + step, 0.42, -0.22), 0.3, 0.7))


def shard(s):
    top, bottom = (Vector((0, 0, 1)), 1.0, 0.9), (Vector((0, 0, -0.35)), 0.0, 0.5)
    ring = [(polar(i / 4 * TAU, 0.22), 0.3, 0.85) for i in range(4)]
    for i in range(4):
        s.face(top, ring[i], ring[(i + 1) % 4])
        s.face(bottom, ring[(i + 1) % 4], ring[i])


SHELLS = {fn.__name__: fn for fn in (crescent, crown, dome, burst, spear, swirl, sigil, column, rays, wisp, shard)}

BONE, BONE_SHADE, BONE_DARK = 0xf1e7cf, 0xd8c8a4, 0x9c8866
WHITE, SOFT = 0xffffff, 0xd8d8d8
WOOD, WOOD_LID, GOLD, FOOT = 0x9a6a3a, 0xb07a44, 0xf2b84b, 0x6a4a28
LID_HINGE = (0, 0.3, 0.5)


def fangs(b):
    """Three curved bone fangs bursting out of cracked earth; about 1.8 m tall."""
    for x, y, h, r, lean in ((0.0, 0.0, 1.85, 0.3, 0.12), (0.34, 0.18, 1.25, 0.2, 0.4), (-0.3, -0.2, 1.05, 0.18, -0.45)):
        pts = [(x, y, 0), (x + lean * h * 0.12, y, h * 0.42), (x + lean * h * 0.3, y, h * 0.75), (x + lean * h * 0.55, y, h)]
        b.tube(pts[:3], [r, r * 0.78, r * 0.48], BONE, None, sides=5, rough=0.08)
        b.tube(pts[2:], [r * 0.48, 0.0], WHITE, None, sides=5, rough=0.04)
        b.tube([(x, y, 0), (x, y, h * 0.16)], [r * 1.25, r * 0.95], BONE_DARK, None, sides=5, rough=0.12)
    for i in range(6):
        a = i / 6 * TAU
        b.rock(0.17, (math.cos(a) * 0.55, math.sin(a) * 0.55, 0.02), 0x6e533a, seed=31 + i, jitter=0.3, detail=0)


def chip_bone(b):
    b.tube([(0, -0.55, 0), (0, 0.55, 0)], [0.17, 0.17], WHITE, None, sides=4, rough=0.08)
    for y in (0.55, -0.55):
        b.ball(0.25, (0, y, 0), SOFT, None, detail=0, rough=0.15)


def chip_rock(b):
    b.rock(0.62, (0, 0, 0), WHITE, scale=(1.1, 0.9, 0.85), seed=41, jitter=0.3, detail=0)


def chip_blob(b):
    b.ball(0.55, (0, 0, 0), WHITE, None, scale=(1, 1, 0.85), detail=1, rough=0.06)


def chip_gem(b):
    b.gem(0.45, 1.25, (0, 0, 0), WHITE, None, sides=4, rough=0.04)


def chest_base(b):
    b.box((0.9, 0.6, 0.5), (0, 0, 0.25), WOOD, None, rough=0.03)
    b.box((0.8, 0.5, 0.04), (0, 0, 0.5), GOLD, None)
    for x in (-0.3, 0.3):
        b.box((0.08, 0.64, 0.5), (x, 0, 0.25), GOLD, None)
    for x, y in ((-0.4, -0.25), (0.4, -0.25), (-0.4, 0.25), (0.4, 0.25)):
        b.ball(0.06, (x, y, 0.04), FOOT, None, detail=0, rough=0.08)


def chest_lid(b):
    """Origin on the hinge, so the game opens it by rotating about X."""
    off = lambda x, y, z: (x - LID_HINGE[0], y - LID_HINGE[1], z - LID_HINGE[2])
    b.cyl(0.3, 0.3, 0.9, off(0, 0, 0.5), WOOD_LID, None, rot=(0, math.pi / 2, 0), segs=8, rings=2)
    for x in (-0.3, 0.3):
        b.cyl(0.32, 0.32, 0.08, off(x, 0, 0.5), GOLD, None, rot=(0, math.pi / 2, 0), segs=8, rings=2)
    b.gem(0.07, 0.2, off(0, -0.33, 0.5), GOLD, None, rot=(math.pi / 2, 0, 0), sides=4)


SOLIDS = {fn.__name__: fn for fn in (fangs, chip_bone, chip_rock, chip_blob, chip_gem, chest_base, chest_lid)}


def cut_below(ob, z=0.0):
    """Drops the buried half of the lid cylinder so the open chest shows an empty lid."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1),
                           clear_inner=True)
    bm.to_mesh(ob.data)
    bm.free()


def build(coll_name="VFX"):
    coll = lib.get_coll(coll_name, clear=True)
    out = {}
    for name, fn in SHELLS.items():
        s = Shell()
        fn(s)
        out[name] = s.to_object(PREFIX + name, coll)
    for name, fn in SOLIDS.items():
        b = builders.ColorBuilder()
        fn(b)
        out[name] = b.to_object(PREFIX + name, coll)
    cut_below(out["chest_lid"])
    return out
