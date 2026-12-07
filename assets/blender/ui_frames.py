"""Neutral grey low-poly slabs and facet fields. tools/pack_frames.py turns their shading into overlays that any CSS
colour can wear, so one render serves every button, card and panel tone.

    import ui_frames
    ui_frames.build(r"C:/tmp/ui")
"""
import os
import random

import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

import ui_kit as k
import ui_stage

SIZE, CUT = 192, 48  # CSS slices these at 64px so the whole chamfered corner stays unstretched
LIGHTS = (("key", 2.4, 10, (-0.45, -0.7, 0.8), (1.0, 1.0, 1.0)),)
CHAMFER = [(CUT, 0), (SIZE, 0), (SIZE, SIZE - CUT), (SIZE - CUT, SIZE), (0, SIZE), (0, CUT)]
OCTAGON = [(58, 0), (134, 0), (192, 58), (192, 134), (134, 192), (58, 192), (0, 134), (0, 58)]
# name: (outline, bevel width, bevel height, centre jitter)
SLABS = {"raised": (CHAMFER, 32, 22, 1.6), "panel": (CHAMFER, 22, 11, 2.2), "inset": (CHAMFER, 26, -16, 1.0),
         "oct": (OCTAGON, 30, 20, 3.0)}


def _point(x, y, d, span):
    return k.pos(x * 32 / span, y * 32 / span, d * 32 / span)


def _ring(outline, inner, height, rng):
    """Zig-zag triangles between the outline and its inset, so every bevel breaks into facets."""
    verts, faces = [], []
    n = len(outline)
    for x, y in outline:
        verts.append((x, y, 0))
    for x, y in inner:
        verts.append((x, y, height * rng.uniform(0.85, 1.15)))
    for i in range(n):
        j = (i + 1) % n
        mid = len(verts)
        verts.append(((outline[i][0] + outline[j][0]) / 2, (outline[i][1] + outline[j][1]) / 2,
                      height * rng.uniform(-0.2, 0.2)))
        faces += [(i, mid, n + i), (mid, n + j, n + i), (mid, j, n + j)]
    return verts, faces


def _centre(verts, faces, count, height, jitter, rng):
    """Fills the inset face with a few large, barely tilted triangles."""
    loop = list(range(count, 2 * count))
    points = [Vector(verts[i][:2]) for i in loop]
    inner = [(SIZE * x, SIZE * y) for x, y in ((0.36, 0.4), (0.68, 0.6))]
    points += [Vector(p) for p in inner]
    edges = [(i, (i + 1) % count) for i in range(count)]
    for x, y in inner:
        loop.append(len(verts))
        verts.append((x, y, height + rng.uniform(-jitter, jitter) * 2))
    _, _, tris, origin, _, _ = delaunay_2d_cdt(points, edges, [list(range(count))], 1, 1e-4)
    faces += [tuple(loop[origin[v][0]] for v in tri) for tri in tris]


def slab(name):
    outline, bevel, height, jitter = SLABS[name]
    rng = random.Random(name)
    verts, faces = _ring(outline, k._inset(outline, bevel), height, rng)
    _centre(verts, faces, len(outline), height, jitter, rng)
    return k.mesh([_point(x, y, d, SIZE) for x, y, d in verts], faces, "grey")


def facet_field(cols, rows, cell, depth, seed, tile_x=False):
    """A jittered triangle grid; with tile_x the left and right edges match so it can repeat."""
    rng = random.Random(seed)
    span = max(cols, rows) * cell
    grid = {}
    for r in range(rows + 1):
        for c in range(cols + 1):
            if tile_x and c == cols:
                x, y, d = grid[(0, r)]
                grid[(c, r)] = (x + cols * cell, y, d)
                continue
            jx = 0 if c in (0, cols) else rng.uniform(-0.3, 0.3)
            jy = 0 if r in (0, rows) else rng.uniform(-0.3, 0.3)
            grid[(c, r)] = ((c + jx) * cell, (r + jy) * cell, rng.uniform(0, depth))
    keys = list(grid)
    faces = []
    for r in range(rows):
        for c in range(cols):
            a, b, d, e = (keys.index(key) for key in ((c, r), (c + 1, r), (c + 1, r + 1), (c, r + 1)))
            faces += [(a, b, d), (a, d, e)] if rng.random() < 0.5 else [(a, b, e), (b, d, e)]
    return k.mesh([_point(x, y, d, span) for x, y, d in grid.values()], faces, "grey")


# name: (builder, picture size)
PARTS = {**{name: ((lambda name=name: slab(name)), (SIZE, SIZE)) for name in SLABS},
         "facets": (lambda: facet_field(8, 4, 64, 22, "facets"), (512, 256)),
         "strip": (lambda: facet_field(8, 1, 32, 11, "strip", tile_x=True), (256, 32))}


def build(out_dir, only=None):
    os.makedirs(out_dir, exist_ok=True)
    ui_stage.open_stage(LIGHTS, ambient=0.45)
    try:
        sc = bpy.context.scene
        k.use(sc.collection)
        for name in only or PARTS:
            builder, size = PARTS[name]
            ob = builder()
            ui_stage.frame([ob], size, yaw=0, pitch=0, margin=1.0)
            ui_stage.render(os.path.join(out_dir, name + ".png"))
            ui_stage._remove(ob)
    finally:
        ui_stage.close_stage()
