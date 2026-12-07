"""Troll: hunched belly, underbite tusks, mossy shoulders and a spiked club in the right fist."""
from mathutils import Matrix

import sculpt_body
from enemy_rig import biped_spec, r, run_cycle, swing_attack
from sculpt_face import Surface
from sculpt_parts import ear, horn, mirrored
from sculpt_weapons import club

DIM = dict(leg=0.36, torso=0.5, shoulder=0.4, arm=0.7, hip=0.17, head=0.3, lean=0.15)
DATA = {"spec": biped_spec(**DIM),
        "colors": {"skin": 0x4fb8a4, "skin2": 0x3f9a8a, "belly": 0x9adcc4, "moss": 0x6aae44, "ear": 0xd8908a,
                   "cloth": 0x8a5a34, "belt": 0x4a3222, "gold": 0xe0b050, "tusk": 0xfff4e0, "hair": 0x35584c,
                   "eye": 0xffe36b, "pupil": 0x241a14, "brow": 0x24564a, "mouth": 0x1f4a40,
                   "wood": 0x7a5236, "iron": 0x6a6e80, "spike": 0xc8cedc}}
Z = 1.1


def torso(S, M):
    rings = [((0, 0.0, 0.30), 0.22, 0.19), ((0, -0.01, 0.43), 0.33, 0.28), ((0, -0.02, 0.50), 0.34, 0.29),
             ((0, -0.05, 0.62), 0.40, 0.34), ((0, -0.07, 0.76), 0.41, 0.31), ((0, -0.08, 0.89), 0.43, 0.27),
             ((0, -0.11, 0.98), 0.28, 0.20), ((0, -0.15, 1.03), 0.13, 0.11)]
    mats = [M['cloth'], M['belt']] + [M['skin']] * 5

    def paint(c):
        if c.z > 0.87 and abs(c.x) > 0.17:
            return M['moss']
        return M['belly'] if c.y < -0.24 and abs(c.x) < 0.26 and 0.5 < c.z < 0.78 else None

    body = sculpt_body.torso(S, rings, mats, split=0.52, soft=0.16, sides=11, paint=paint, twist=True,
                             jitter=0.03, seed=2)
    Surface(S, body).decal([(-0.075, 0.50), (0.075, 0.50), (0.075, 0.43), (-0.075, 0.43)], M['gold'], "hips", 0.016, 1)
    front = Matrix.Translation((0, -0.30, 0))
    S.slab([(-0.19, 0.45), (0.19, 0.45), (0.14, 0.24), (0.06, 0.31), (0.0, 0.19), (-0.07, 0.30), (-0.15, 0.25)],
           0.04, M['cloth'], "hips", front)


def head(S, M):
    skull = S.hull(mirrored([
        (0.0, -0.12, Z + 0.25), (0.15, -0.16, Z + 0.21), (0.13, -0.02, Z + 0.22), (0.25, -0.24, Z + 0.07),
        (0.13, -0.40, Z + 0.07), (0.0, -0.42, Z + 0.09), (0.28, -0.12, Z + 0.02), (0.22, 0.02, Z + 0.05),
        (0.24, -0.34, Z - 0.07), (0.11, -0.43, Z - 0.07), (0.24, -0.05, Z - 0.12), (0.12, 0.03, Z - 0.1),
        (0.0, 0.05, Z + 0.1)]), M['skin'], "head")
    jaw = S.hull(mirrored([
        (0.26, -0.28, Z - 0.08), (0.16, -0.47, Z - 0.09), (0.0, -0.50, Z - 0.09), (0.27, -0.20, Z - 0.16),
        (0.18, -0.42, Z - 0.22), (0.0, -0.45, Z - 0.24), (0.2, -0.10, Z - 0.18), (0.0, -0.14, Z - 0.24)]), M['skin2'], "head")
    face = Surface(S, skull, jaw)
    face.eyes(0.115, Z + 0.015, 0.05, 0.048, (M['eye'], M['pupil'], M['shine']), "head")
    face.brows((0.035, Z + 0.062), (0.2, Z + 0.10), M['brow'], "head", 0.038, 0.016)
    face.decal([(-0.17, Z - 0.095), (0.17, Z - 0.095), (0.12, Z - 0.125), (-0.12, Z - 0.125)], M['mouth'], "head", 0.008, 1)
    S.hull(mirrored([(0.0, -0.50, Z - 0.035), (0.075, -0.43, Z - 0.05), (0.04, -0.41, Z + 0.045), (0.0, -0.46, Z + 0.03),
                     (0.0, -0.40, Z - 0.07)]), M['belly'], "head")
    rim = [(0.23, -0.17, Z - 0.05), (0.26, -0.15, Z + 0.07), (0.42, -0.12, Z + 0.14), (0.38, -0.14, Z + 0.0),
           (0.31, -0.16, Z - 0.06)]
    for s in (1, -1):
        horn(S, [(s * 0.14, -0.44, Z - 0.14), (s * 0.17, -0.52, Z - 0.05), (s * 0.18, -0.50, Z + 0.05)], 0.043, M['tusk'], "head")
        ear(S, s, rim, M['skin'], M['ear'], "head", 0.06)
    for x, y, h, tilt in ((0.0, -0.13, 0.17, 0.02), (0.09, -0.09, 0.12, 0.09), (-0.09, -0.08, 0.13, -0.08), (0.0, -0.02, 0.11, 0.0)):
        S.cone((x, y, Z + 0.19), (x + tilt, y + 0.06, Z + 0.22 + h), 0.055, M['hair'], "head")


def limbs(S, M):
    J = sculpt_body.joints(DATA['spec'])
    radii, mats = (0.14, 0.105, 0.088), (M['skin'], M['skin'], M['belt'], M['skin2'])
    sculpt_body.arm(S, *sculpt_body.arm_points(J, 1), 1, radii, mats, 0.23, cuff=1.0)
    sculpt_body.armed_arm(S, *sculpt_body.arm_points(J, -1), -1, radii, mats, 0.24, (-0.16, -0.93, 0.34),
                          club(S, M['wood'], M['iron'], M['spike'], 0.043, 0.8))
    sculpt_body.legs(S, J, (0.15, 0.115, 0.095), (M['cloth'], M['skin'], M['skin2']), 0.25, 0.3)
    for s in (1, -1):
        for dx in (-0.07, 0.0, 0.07):
            S.cone((s * 0.177 + dx, -0.19, 0.045), (s * 0.177 + dx * 1.15, -0.27, 0.02), 0.032, M['tusk'],
                   f"shin.{sculpt_body.SIDE[s]}")


def parts(S, M):
    torso(S, M)
    head(S, M)
    limbs(S, M)


def anims(arm):
    carry = {"upperarm.R": r(-0.35, 0, 0.2), "forearm.R": r(-0.55)}
    run = run_cycle(arm, "EN_troll_Run", stride=0.55, bounce=0.06, lean=0.25, swing=0.6, arms=carry)
    return run, swing_attack(arm, "EN_troll_Attack", lean=0.25)
