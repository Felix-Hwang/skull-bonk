"""The hero skeleton on the existing 18-bone rig (bone names and rest pose are unchanged).
Front is -Y, left (L) is +X."""
import math

import bpy
from mathutils import Matrix, Vector

import lib
import paint
import sculpt
import skeleton_limbs
import skeleton_skull
from sculpt_face import Surface

COLORS = {"bone": ("SK_Bone", 0xf6edd4), "shade": ("SK_BoneShade", 0xdac79c), "dark": ("SK_Dark", 0x1d1528),
          "tooth": ("SK_Tooth", 0xfffbee), "scarf": ("SK_Scarf", 0x3a7de0), "shine": ("SK_Shine", 0xffffff)}
GLOW = ("SK_Eye", 0x4fd8a8, 1.6)


def materials():
    M = {k: lib.make_mat(name, col, 0.85) for k, (name, col) in COLORS.items()}
    M['eye'] = lib.make_mat(GLOW[0], GLOW[1], 0.4, emit=GLOW[2])
    return M


def spine_column(S, M):
    rings = []
    for i, z in enumerate((0.98, 1.08, 1.16, 1.24, 1.32, 1.42, 1.52, 1.62, 1.72)):
        r = 0.078 if i % 2 else 0.06
        bone = "hips" if z < 1.05 else "spine" if z < 1.4 else sculpt.blend("spine", "chest", 0.5) if z < 1.46 else "chest"
        rings.append(((0, 0.06, z), r, r, bone))
    S.loft(rings, 6, M['shade'])
    neck = [((0, 0.05, 1.68), 0.055, 0.055, "chest"), ((0, 0.03, 1.80), 0.048, 0.048, sculpt.blend("chest", "head", 0.5)),
            ((0, 0.01, 1.96), 0.06, 0.06, "head")]
    S.loft(neck, 6, M['shade'])


def ribcage(S, M):
    for k, (z, width) in enumerate(((1.62, 0.25), (1.50, 0.255), (1.38, 0.225), (1.27, 0.165))):
        bone = "chest" if z >= 1.46 else "spine"
        for s in (1, -1):
            path = [(0.02, 0.07, z + 0.03), (0.16, 0.075, z + 0.02), (width, -0.03, z), (width * 0.7, -0.15, z - 0.03),
                    (0.02, -0.18, z - 0.02)]
            S.loft([((s * x, y, h), 0.036, 0.036) for x, y, h in path], 5, M['bone'], bone)
    S.loft([((0, -0.18, 1.69), 0.05, 0.03), ((0, -0.19, 1.46), 0.042, 0.028), ((0, -0.18, 1.24), 0.024, 0.022)], 5, M['bone'], "chest")
    for s in (1, -1):
        S.loft([((s * 0.02, -0.17, 1.66), 0.03, 0.03), ((s * 0.17, -0.09, 1.69), 0.026, 0.026), ((s * 0.33, 0.0, 1.63), 0.03, 0.03)],
               5, M['bone'], "chest")
        S.loft([((s * 0.03, 0.07, 1.64), 0.03, 0.03), ((s * 0.31, 0.02, 1.63), 0.026, 0.026)], 5, M['bone'], "chest")


def pelvis(S, M):
    pts = []
    for s in (1, -1):
        pts += [(s * 0.06, -0.09, 0.90), (s * 0.19, -0.07, 1.06), (s * 0.23, 0.02, 1.07), (s * 0.18, 0.10, 1.03),
                (s * 0.17, 0.0, 0.89), (s * 0.05, 0.11, 0.97), (s * 0.06, -0.08, 1.01)]
    S.hull(pts, M['bone'], "hips")
    surface = Surface(S, S.hull([(-0.09, -0.095, 0.99), (0.09, -0.095, 0.99), (0.0, -0.10, 0.92), (0.0, 0.0, 0.96)],
                                               M['bone'], "hips"))
    surface.decal([(-0.045, 0.98), (0.045, 0.98), (0.0, 0.94)], M['dark'], "hips", 0.008, 1)


def scarf(S, M):
    S.loft([((0, 0.0, 1.645), 0.20, 0.215), ((0, 0.0, 1.725), 0.235, 0.225), ((0, 0.01, 1.80), 0.13, 0.12)], 9, M['scarf'], "chest",
           jitter=0.05, seed=3, twist=True)
    S.knob((0.17, -0.15, 1.69), 0.07, M['scarf'], "chest")
    for x, droop, length in ((0.07, 0.0, 1.0), (-0.07, 0.09, 0.78)):
        outline = [(0.0, 0.03), (0.20 * length, 0.0), (0.52 * length, -0.17), (0.40 * length, -0.21), (0.46 * length, -0.34),
                   (0.18 * length, -0.20), (0.0, -0.08)]
        place = Matrix.Translation(Vector((x, 0.18, 1.72 - droop))) @ Matrix.Rotation(math.radians(90), 4, "Z")
        S.slab(outline, 0.028, M['scarf'], "chest", place)


def build(coll_name="Skeleton"):
    M = materials()
    arm = bpy.data.objects["Skeleton"]
    bones = [b.name for b in arm.data.bones]
    S = sculpt.Sculptor(bones, list(M.values()))
    skeleton_skull.skull(S, M)
    spine_column(S, M)
    ribcage(S, M)
    pelvis(S, M)
    skeleton_limbs.arms(S, M)
    skeleton_limbs.legs(S, M)
    scarf(S, M)
    coll = lib.get_coll(coll_name)
    old = bpy.data.objects.get("Skeleton_Low")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    mesh = S.to_object("Skeleton_Low", coll)
    paint.paint(mesh)
    lib.bind(mesh, arm)
    return arm, mesh
