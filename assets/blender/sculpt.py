"""Faceted character parts merged into one skinned mesh. Front is -Y, left (L) is +X.

Every part takes weights as a bone name or {bone: weight}, so a limb can be one skin that bends at its joint."""
import math
import random

import bmesh
import bpy
from mathutils import Vector

X, Y = Vector((1, 0, 0)), Vector((0, 1, 0))


def blend(a, b, t):
    return {a: 1.0 - t, b: t}


def _frames(centres):
    """A ring orientation per centre, carried along the path so rings never flip against each other."""
    tangents = []
    for i in range(len(centres)):
        step = centres[min(i + 1, len(centres) - 1)] - centres[max(i - 1, 0)]
        tangents.append(step.normalized() if step.length > 1e-6 else Vector((0, 0, 1)))
    first = tangents[0]
    ref = X if abs(first.x) < 0.9 else Y
    u = (ref - first * ref.dot(first)).normalized()
    v = first.cross(u).normalized()
    if abs(first.z) > 0.5 and first.z < 0:
        v = -v
    out = [(u, v)]
    for prev, cur in zip(tangents, tangents[1:]):
        turn = prev.rotation_difference(cur)
        u, v = turn @ u, turn @ v
        out.append((u, v))
    return out


class Sculptor:
    def __init__(self, bones, mats):
        self.bm = bmesh.new()
        self.dl = self.bm.verts.layers.deform.verify()
        self.bones = bones
        self.mats = mats
        self.held = []

    def mesh(self, coords, faces, face_mats, weights, closed=True):
        """Adds raw geometry. weights: one entry for the whole part or a list with one per vertex."""
        tmp = bmesh.new()
        verts = [tmp.verts.new(c) for c in coords]
        made = []
        for loop, mat in zip(faces, face_mats):
            face = tmp.faces.new([verts[i] for i in loop])
            made.append((face, mat))
        if closed:
            bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
        per_vertex = weights if isinstance(weights, list) else [weights] * len(coords)
        placed = [self._vertex(v.co, w) for v, w in zip(verts, per_vertex)]
        tmp.verts.index_update()
        for face, mat in made:
            new = self.bm.faces.new([placed[v.index] for v in face.verts])
            new.material_index = self.mats.index(mat)
            new.smooth = False
        polys = [[v.index for v in face.verts] for face, _ in made]
        tmp.free()
        return [Vector(c) for c in coords], polys

    def _vertex(self, co, weights):
        vert = self.bm.verts.new(co)
        pairs = weights.items() if isinstance(weights, dict) else ((weights, 1.0),)
        for bone, w in pairs:
            if w > 0:
                vert[self.dl][self.bones.index(bone)] = w
        return vert

    def loft(self, rings, sides, mats, weights=None, paint=None, jitter=0.0, seed=1, twist=False):
        """rings: (centre, radius_u, radius_v[, weights]). mats: one material or one per ring interval.
        paint(face_centre) may override a face's material."""
        rng = random.Random(seed)
        centres = [Vector(r[0]) for r in rings]
        coords, per_vertex = [], []
        for i, (ring, (u, v)) in enumerate(zip(rings, _frames(centres))):
            for k in range(sides):
                a = (k + 0.5 + (0.5 * (i % 2) if twist else 0.0)) / sides * math.tau - math.pi / 2
                j = 1 + rng.uniform(-jitter, jitter)
                coords.append(centres[i] + u * (math.cos(a) * ring[1] * j) + v * (math.sin(a) * ring[2] * j))
                per_vertex.append(ring[3] if len(ring) > 3 else weights)
        bands = mats if isinstance(mats, list) else [mats] * (len(rings) - 1)
        faces, face_mats = [], []
        for i in range(len(rings) - 1):
            for k in range(sides):
                a, b = i * sides + k, i * sides + (k + 1) % sides
                c, d = a + sides, b + sides
                if not twist:
                    quads = [(a, b, d, c)]
                elif i % 2 == 0:
                    quads = [(a, b, c), (b, d, c)]
                else:
                    quads = [(a, d, c), (a, b, d)]
                faces += quads
                face_mats += [bands[i]] * len(quads)
        faces += [tuple(range(sides))[::-1], tuple(range((len(rings) - 1) * sides, len(rings) * sides))]
        face_mats += [bands[0], bands[-1]]
        if paint:
            for n, loop in enumerate(faces):
                picked = paint(sum((coords[i] for i in loop), Vector()) / len(loop))
                if picked is not None:
                    face_mats[n] = picked
        return self.mesh(coords, faces, face_mats, per_vertex)

    def hull(self, points, mat, weights, paint=None):
        """Convex solid around the points; paint(face_centre, face_points) may return another material."""
        tmp = bmesh.new()
        verts = [tmp.verts.new(p) for p in points]
        result = bmesh.ops.convex_hull(tmp, input=verts)
        loose = {v for v in result["geom_interior"] + result["geom_unused"] if isinstance(v, bmesh.types.BMVert)}
        bmesh.ops.delete(tmp, geom=[v for v in loose if v.is_valid], context="VERTS")
        tmp.verts.index_update()
        coords = [v.co.copy() for v in tmp.verts]
        faces = [[v.index for v in f.verts] for f in tmp.faces]
        face_mats = []
        for loop in faces:
            pts = [coords[i] for i in loop]
            face_mats.append((paint and paint(sum(pts, Vector()) / len(pts), pts)) or mat)
        tmp.free()
        return self.mesh(coords, faces, face_mats, weights)

    def knob(self, centre, radius, mat, weights, scale=(1, 1, 1)):
        """A 24-face joint ball: turning about its own centre it stays seated in the torso."""
        c = Vector(centre)
        corner = radius * 0.64
        pts = [(radius, 0, 0), (-radius, 0, 0), (0, radius, 0), (0, -radius, 0), (0, 0, radius), (0, 0, -radius)]
        pts += [(sx * corner, sy * corner, sz * corner) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        return self.hull([c + Vector((p[0] * scale[0], p[1] * scale[1], p[2] * scale[2])) for p in pts], mat, weights)

    def cone(self, base, tip, radius, mat, weights, sides=4):
        """A spike, tooth or horn tip."""
        base, tip = Vector(base), Vector(tip)
        u, v = _frames([base, tip])[0]
        coords = [base + (u * math.cos(k / sides * math.tau) + v * math.sin(k / sides * math.tau)) * radius for k in range(sides)]
        coords.append(tip)
        faces = [(k, (k + 1) % sides, sides) for k in range(sides)] + [tuple(range(sides))[::-1]]
        return self.mesh(coords, faces, [mat] * len(faces), weights)

    def slab(self, outline, thickness, mat, weights, matrix):
        """A flat (x, z) outline given thickness along Y, then placed by matrix. weights may be a function of (x, z)."""
        n = len(outline)
        coords = [matrix @ Vector((x, side * thickness / 2, z)) for side in (-1, 1) for x, z in outline]
        faces = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]]
        faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        if callable(weights):
            weights = [weights(x, z) for _ in (-1, 1) for x, z in outline]
        return self.mesh(coords, faces, [mat] * len(faces), weights)

    def turn(self, start, pivot, matrix):
        """Rotates everything added since vertex number 'start' about a pivot."""
        self.bm.verts.ensure_lookup_table()
        bmesh.ops.rotate(self.bm, verts=self.bm.verts[start:], cent=Vector(pivot), matrix=matrix)

    def to_object(self, name, coll):
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        ob["held"] = [i for span in self.held for i in range(*span)]
        for bone in self.bones:
            ob.vertex_groups.new(name=bone)
        return ob
