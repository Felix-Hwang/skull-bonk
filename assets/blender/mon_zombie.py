"""Zombie: torn shirt, mismatched eyes, stitches and slack clawing hands reaching forward."""
from mathutils import Vector

import sculpt_body
from enemy_rig import biped_spec, r, run_cycle, swing_attack
from sculpt_face import Surface, oval
from sculpt_hands import open_hand
from sculpt_parts import ear, mirrored

DIM = dict(leg=0.38, torso=0.42, shoulder=0.24, arm=0.5, hip=0.11, head=0.3)
DATA = {"spec": biped_spec(**DIM),
        "colors": {"skin": 0x93c46e, "skin2": 0x7aa85a, "ear": 0xb87a80, "shirt": 0x4d6cb8, "shirt2": 0x3c568f,
                   "pants": 0x6a5844, "belt": 0x3f2f22, "boot": 0x4a362a, "hair": 0x3c342c, "bone": 0xf0e8cc,
                   "eye": 0xf6f4d0, "pupil": 0x2a1e18, "dark": 0x33281f, "tooth": 0xf4ecc8}}
Z = 1.04


def torso(S, M):
    rings = [((0, 0.0, 0.33), 0.14, 0.115), ((0, 0.0, 0.40), 0.19, 0.15), ((0, 0.0, 0.455), 0.185, 0.145),
             ((0, -0.005, 0.58), 0.20, 0.155), ((0, 0.0, 0.72), 0.23, 0.15), ((0, 0.0, 0.805), 0.12, 0.10)]
    mats = [M['pants'], M['belt'], M['shirt'], M['shirt'], M['shirt']]
    body = sculpt_body.torso(S, rings, mats, split=0.5, soft=0.14, jitter=0.03, seed=8)
    surface = Surface(S, body)
    surface.decal([(0.045, 0.64), (0.15, 0.66), (0.17, 0.55), (0.115, 0.50), (0.05, 0.54)], M['dark'], "spine", 0.008, 2)
    for z in (0.545, 0.595):
        surface.decal([(0.06, z), (0.158, z + 0.012), (0.158, z + 0.032), (0.06, z + 0.02)], M['bone'], "spine", 0.016, 1)
    surface.decal([(-0.16, 0.62), (-0.07, 0.635), (-0.065, 0.55), (-0.155, 0.54)], M['shirt2'], "spine", 0.011, 2)
    surface.decal([(-0.05, 0.79), (0.05, 0.79), (0.0, 0.70)], M['skin'], "spine", 0.009, 2)
    for x, drop in ((-0.14, 0.09), (-0.03, 0.14), (0.09, 0.07)):
        y = surface.at(x, 0.47).y
        S.hull([(x - 0.055, y - 0.012, 0.475), (x + 0.055, y - 0.012, 0.475), (x, y - 0.016, 0.475 - drop),
                (x - 0.05, y + 0.02, 0.475), (x + 0.05, y + 0.02, 0.475)], M['shirt'], "hips")


def head(S, M):
    top = Z + 0.17
    skull = S.hull([
        (0.0, -0.05, Z + 0.28), (0.17, -0.1, Z + 0.22), (-0.14, -0.11, Z + 0.25), (0.14, 0.13, Z + 0.22), (-0.15, 0.14, Z + 0.21),
        (0.26, -0.14, Z + 0.09), (-0.25, -0.15, Z + 0.11), (0.0, -0.27, Z + 0.12), (0.28, 0.06, Z + 0.07), (-0.28, 0.05, Z + 0.08),
        (0.0, 0.26, Z + 0.1), (0.25, -0.17, Z - 0.07), (-0.24, -0.18, Z - 0.06), (0.0, -0.29, Z - 0.04), (0.23, 0.13, Z - 0.08),
        (-0.23, 0.13, Z - 0.08), (0.14, -0.22, Z - 0.22), (-0.12, -0.23, Z - 0.21), (0.0, -0.25, Z - 0.24),
        (0.17, 0.06, Z - 0.18), (-0.17, 0.06, Z - 0.18), (0.0, 0.2, Z - 0.12)],
        M['skin'], "head", paint=lambda c, vs: M['hair'] if c.z > top or (c.y > 0.1 and c.z > Z) else None)
    face = Surface(S, skull)
    for x, z, size in ((-0.11, Z + 0.03, 0.072), (0.115, Z + 0.015, 0.05)):
        face.decal(oval(x, z, size, size), M['eye'], "head", 0.01)
        face.decal(oval(x + 0.012, z - 0.006, size * 0.36, size * 0.36, 6), M['pupil'], "head", 0.019, 1)
    face.decal([(-0.2, Z + 0.115), (-0.04, Z + 0.1), (-0.04, Z + 0.128), (-0.19, Z + 0.148)], M['dark'], "head", 0.014, 2)
    face.decal([(0.045, Z + 0.075), (0.18, Z + 0.1), (0.18, Z + 0.128), (0.045, Z + 0.1)], M['dark'], "head", 0.014, 2)
    face.decal([(-0.11, Z - 0.095), (0.1, Z - 0.085), (0.075, Z - 0.17), (-0.085, Z - 0.175)], M['dark'], "head", 0.009)
    for x, z, h in ((-0.06, Z - 0.097, -0.032), (0.045, Z - 0.09, -0.032), (-0.01, Z - 0.17, 0.03)):
        face.decal([(x - 0.017, z), (x + 0.017, z), (x + 0.012, z + h), (x - 0.012, z + h)], M['tooth'], "head", 0.017, 1)
    face.decal([(0.13, Z - 0.045), (0.215, Z - 0.11), (0.205, Z - 0.125), (0.12, Z - 0.06)], M['dark'], "head", 0.01, 2)
    for x, z in ((0.145, Z - 0.062), (0.185, Z - 0.093)):
        face.decal([(x - 0.012, z - 0.022), (x - 0.002, z - 0.028), (x + 0.018, z + 0.016), (x + 0.008, z + 0.022)],
                   M['dark'], "head", 0.014, 1)
    S.hull(mirrored([(0.0, -0.34, Z - 0.045), (0.04, -0.27, Z - 0.055), (0.0, -0.27, Z + 0.025)]), M['skin2'], "head")
    rim = [(0.24, -0.03, Z - 0.06), (0.26, -0.01, Z + 0.05), (0.37, 0.0, Z + 0.07), (0.36, -0.01, Z - 0.03), (0.3, -0.02, Z - 0.07)]
    for s in (1, -1):
        ear(S, s, rim, M['skin'], M['ear'], "head", 0.05)
    for x, y, dx in ((0.03, -0.1, 0.07), (-0.07, -0.03, -0.09), (0.06, 0.05, 0.1)):
        S.cone((x, y, Z + 0.24), (x + dx, y - 0.04, Z + 0.37), 0.04, M['hair'], "head")


def limbs(S, M):
    J = sculpt_body.joints(DATA['spec'])
    for s, cuff in ((1, M['shirt']), (-1, M['skin'])):
        shoulder, elbow, wrist = sculpt_body.arm_points(J, s)
        mats = (M['shirt'], M['skin'], cuff, M['skin'])
        sculpt_body.arm(S, shoulder, elbow, wrist, s, (0.082, 0.056, 0.046), mats, 0.15, hand=None)
        open_hand(S, wrist, Vector(wrist) - Vector(elbow), s, 0.15, M['skin'], f"forearm.{sculpt_body.SIDE[s]}", M['bone'])
    sculpt_body.legs(S, J, (0.096, 0.074, 0.06), (M['pants'], M['pants'], M['boot']), 0.18, 0.24)


def parts(S, M):
    torso(S, M)
    head(S, M)
    limbs(S, M)


def anims(arm):
    reach = {"upperarm.L": r(-1.45, 0, -0.1), "forearm.L": r(-0.15), "upperarm.R": r(-1.3, 0, 0.15), "forearm.R": r(-0.3)}
    run = run_cycle(arm, "EN_zombie_Run", stride=0.45, bounce=0.03, lean=0.2, swing=0.0, arms=reach, head=0.35)
    return run, swing_attack(arm, "EN_zombie_Attack", both=True, lean=0.2)
