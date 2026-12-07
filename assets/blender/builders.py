"""Part builders. Each primitive builds a bmesh, roughens it into facets and merges it into one mesh.

Builder: every part is bound to one bone and one material (the monsters).
ColorBuilder: 'mat' is a hex colour stored per face on one palette material (props, map, pickups)."""
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import facet
import lib
import shapes

CYL_SEGS, LIMB_SEGS = 8, 6
ROUGH_BALL, ROUGH_TUBE, ROUGH_ROCK = 0.16, 0.1, 0.2
ROUGH_BLOCK, ROUGH_WALL, BLOCK_MIN, BLOCK_CELL, MAX_CUTS = 0.05, 0.035, 1.0, 1.4, 4


def ball_detail(segs, rings):
    return 0 if segs * rings <= 15 else 1


class Shapes:
    """Primitive generators shared by both builders; a subclass supplies _merge."""

    _count = 0

    def _seed(self):
        self._count += 1
        return self._count * 7919 + 13

    @staticmethod
    def _scale(tmp, scale):
        for v in tmp.verts:
            v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))

    def _place(self, tmp, loc, rot, mat, bone, rough, **shade):
        facet.finish(tmp, self._seed(), rough)
        self._merge(tmp, Matrix.LocRotScale(Vector(loc), Euler(rot), None), mat, bone, **shade)

    def box(self, size, loc, mat, bone, rot=(0, 0, 0), taper=None, rough=None, **shade):
        big = sorted(size)[1] >= BLOCK_MIN
        cuts = tuple(max(1, min(MAX_CUTS, round(d / BLOCK_CELL))) if big else 1 for d in size)
        if rough is None:
            rough = ROUGH_BLOCK if big else 0.0
        shade.pop("bevel", None)
        shade.pop("bevel_segs", None)
        self._place(shapes.block(size, cuts, taper), loc, rot, mat, bone, rough, **shade)

    def cyl(self, r1, r2, depth, loc, mat, bone, rot=(0, 0, 0), segs=10, rings=None, rough=None, **shade):
        segs = min(segs, CYL_SEGS)
        if rough is None:
            rough = ROUGH_TUBE if max(r1, r2) < 0.8 else ROUGH_WALL
        rings = rings or max(2, min(3, round(depth / 3.0) + 1))
        zs = [-depth / 2 + depth * i / (rings - 1) for i in range(rings)]
        radii = [r1 + (r2 - r1) * i / (rings - 1) for i in range(rings)]
        shade.pop("bevel", None)
        self._place(shapes.tube([(0, 0, z) for z in zs], radii, sides=segs), loc, rot, mat, bone, rough, **shade)

    def seg(self, a, b, r1, r2, mat, bone, segs=8, rough=ROUGH_TUBE, bulge=0.0, **shade):
        a, b = Vector(a), Vector(b)
        d = b - a
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        length = d.length
        if bulge:
            zs, radii = [-length / 2, 0, length / 2], [r1, (r1 + r2) / 2 * (1 + bulge), r2]
        else:
            zs, radii = [-length / 2, length / 2], [r1, r2]
        tmp = shapes.tube([(0, 0, z) for z in zs], radii, sides=min(segs, LIMB_SEGS))
        self._place(tmp, (a + b) / 2, q.to_euler(), mat, bone, rough, **shade)

    def tube(self, points, radii, mat, bone, sides=5, squash=1.0, rough=ROUGH_TUBE, **shade):
        """A bent limb, horn, branch or tail along a polyline with a radius per point (world/local coordinates)."""
        self._place(shapes.tube(points, radii, sides=sides, squash=squash), (0, 0, 0), (0, 0, 0), mat, bone, rough, **shade)

    def lathe(self, profile, loc, mat, bone, sides=7, rot=(0, 0, 0), rough=ROUGH_TUBE, **shade):
        """Solid of revolution from [(radius, z), ...], bottom to top: pots, towers, mushrooms, lamps."""
        tmp = shapes.tube([(0, 0, z) for _, z in profile], [r for r, _ in profile], sides=sides)
        self._place(tmp, loc, rot, mat, bone, rough, **shade)

    def prism(self, outline, thickness, loc, mat, bone, rot=(0, 0, 0), taper=1.0, rough=0.0, **shade):
        """A flat slab from an (x, z) outline: ears, fins, leaves, blades, banners."""
        self._place(shapes.prism(outline, thickness, taper), loc, rot, mat, bone, rough, **shade)

    def gem(self, radius, height, loc, mat, bone, rot=(0, 0, 0), sides=5, rough=0.06, **shade):
        self._place(shapes.gem(radius, height, sides), loc, rot, mat, bone, rough, **shade)

    def ball(self, r, loc, mat, bone, scale=(1, 1, 1), rot=(0, 0, 0), segs=12, rings=8, detail=None, rough=ROUGH_BALL, **shade):
        detail = ball_detail(segs, rings) if detail is None else detail
        tmp = shapes.ico(r, detail)
        self._scale(tmp, scale)
        self._place(tmp, loc, rot, mat, bone, rough, **shade)

    def rock(self, r, loc, mat, bone=None, scale=(1, 1, 1), rot=(0, 0, 0), seed=0, jitter=0.25, detail=1, **shade):
        rng = random.Random(seed)
        tmp = shapes.ico(r, detail)
        floor = -r * scale[2] * 0.35
        for v in tmp.verts:
            k = 1 + (rng.random() - 0.5) * 2 * jitter
            v.co = Vector((v.co.x * scale[0] * k, v.co.y * scale[1] * k, max(floor, v.co.z * scale[2] * k)))
        facet.triangulate(tmp)
        self._merge(tmp, Matrix.LocRotScale(Vector(loc), Euler(rot), None), mat, bone, **shade)

    def disc(self, r, loc, mat, bone, normal=(0, -1, 0), scale=(1, 1), segs=8):
        """One-sided flat n-gon facing 'normal': eyes, highlights, spots."""
        tmp = bmesh.new()
        bmesh.ops.create_circle(tmp, cap_ends=True, segments=segs, radius=r)
        for v in tmp.verts:
            v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], 0))
        q = Vector((0, 0, 1)).rotation_difference(Vector(normal).normalized())
        self._merge(tmp, Matrix.LocRotScale(Vector(loc), q, None), mat, bone)


class Builder(Shapes):
    def __init__(self, bones, mats):
        self.bm = bmesh.new()
        self.dl = self.bm.verts.layers.deform.verify()
        self.bones = bones
        self.mats = mats

    def _merge(self, tmp, matrix, mat, bone, **_):
        tmp.transform(matrix)
        mi = self.mats.index(mat)
        gi = self.bones.index(bone)
        vmap = {}
        for v in tmp.verts:
            nv = self.bm.verts.new(v.co)
            nv[self.dl][gi] = 1.0
            vmap[v] = nv
        for f in tmp.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                continue
            nf.material_index = mi
            nf.smooth = False
        tmp.free()

    def to_object(self, name, coll):
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        for b in self.bones:
            ob.vertex_groups.new(name=b)
        return ob


def vertex_tone(base, co):
    """Tone varies per vertex, not per face, so neighbouring faces still share vertices and the map file stays small."""
    return facet.tone(base, facet.face_key(co), 0.0)


class ColorBuilder(Shapes):
    def __init__(self, emissive=()):
        self.bm = bmesh.new()
        self.cl = self.bm.loops.layers.float_color.new("Color")
        self.emissive = set(emissive)
        self.bones = [None]
        self.mats = [lib.palette_mat("Palette")]

    def _material_index(self, col):
        if col not in self.emissive:
            return 0
        mat = lib.make_mat(f"Glow_{col:06x}", col, 0.4, emit=1.0)
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _merge(self, tmp, matrix, col, bone=None, **_):
        tmp.transform(matrix)
        base = lib.hexcol(col)
        glow = col in self.emissive
        mi = self._material_index(col)
        vmap = {v: self.bm.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                continue
            nf.material_index = mi
            nf.smooth = False
            for lp in nf.loops:
                lp[self.cl] = base if glow else vertex_tone(base, lp.vert.co)
        tmp.free()

    def to_object(self, name, coll):
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        return ob


def _surface(center, loc, normal):
    if center is None:
        return Vector(normal).normalized()
    return (Vector(loc) - Vector(center)).normalized()


def eyes(B, loc, gap, size, cols, bone, center=None, normal=(0, -1, 0), look=(0.0, -0.12), segs=8):
    """Big cartoon eyes: sclera, pupil and a highlight, mirrored across x.
    cols = (sclera, pupil, shine) as materials (Builder) or hex colors (ColorBuilder).
    center: the head's centre, so each eye faces out of a round head."""
    sclera, pupil, shine = cols
    x, y, z = loc
    for s in (1, -1):
        p = Vector((s * gap, y, z))
        n = _surface(center, p, normal)
        side = n.cross(Vector((0, 0, 1))).normalized() if abs(n.z) < 0.99 else Vector((1, 0, 0))
        up = side.cross(n).normalized()
        B.disc(size, p, sclera, bone, n, scale=(1, 1.12), segs=segs)
        pp = p + n * size * 0.06 + side * (s * look[0] * size) + up * (look[1] * size)
        B.disc(size * 0.62, pp, pupil, bone, n, segs=max(5, segs - 2))
