"""Mushroom soldier: the stem is its body and face, the spotted cap its head, a spear thrust from the right."""
from mathutils import Matrix

import sculpt_body
from enemy_rig import ATTACK_FRAMES, biped_spec, r, run_cycle
from lib import animate
from sculpt_face import Surface
from sculpt_weapons import spear

DIM = dict(leg=0.24, torso=0.4, shoulder=0.2, arm=0.32, hip=0.1, head=0.4)
DATA = {"spec": biped_spec(**DIM),
        "colors": {"stem": 0xf4e4c6, "gill": 0xe0c49a, "cap": 0xe0404a, "rim": 0xb82f3e, "spot": 0xfff4e0,
                   "belt": 0x6a4a34, "gold": 0xecbb4c, "boot": 0x7a5238, "eye": 0xfffaf0, "pupil": 0x2a1a22,
                   "brow": 0x5a3a2a, "mouth": 0x5a2a2a, "wood": 0x8a5a34, "cord": 0xd1453b, "steel": 0xc4cbd8}}


def stem(S, M):
    rings = [((0, 0.0, 0.20), 0.15, 0.13), ((0, 0.0, 0.265), 0.205, 0.17), ((0, 0.0, 0.325), 0.215, 0.18),
             ((0, 0.0, 0.46), 0.235, 0.205), ((0, 0.0, 0.60), 0.215, 0.19), ((0, 0.0, 0.72), 0.17, 0.15),
             ((0, 0.0, 0.78), 0.13, 0.12)]
    mats = [M['stem'], M['belt'], M['stem'], M['stem'], M['stem'], M['stem']]
    body = sculpt_body.torso(S, rings, mats, split=0.34, soft=0.1)
    surface = Surface(S, body)
    surface.decal([(-0.04, 0.325), (0.04, 0.325), (0.04, 0.268), (-0.04, 0.268)], M['gold'], "hips", 0.012, 1)
    surface.eyes(0.085, 0.53, 0.052, 0.062, (M['eye'], M['pupil'], M['shine']), "spine", 0.01)
    surface.brows((0.028, 0.597), (0.148, 0.632), M['brow'], "spine", 0.026)
    surface.decal([(-0.075, 0.43), (0.0, 0.446), (0.075, 0.43), (0.04, 0.395), (-0.04, 0.395)], M['mouth'], "spine", 0.009, 1)


def cap(S, M):
    rings = [((0, 0, 0.74), 0.15, 0.15), ((0, 0, 0.705), 0.40, 0.40), ((0, 0, 0.725), 0.52, 0.52),
             ((0, 0, 0.79), 0.545, 0.545), ((0, 0, 0.90), 0.48, 0.48), ((0, 0, 1.01), 0.355, 0.355),
             ((0, 0, 1.09), 0.20, 0.20), ((0, 0, 1.12), 0.05, 0.05)]
    mats = [M['gill'], M['gill'], M['rim'], M['cap'], M['cap'], M['cap'], M['cap']]
    start = len(S.bm.verts)
    dome = S.loft(rings, 11, mats, "head", jitter=0.03, seed=9, twist=True)
    surface = Surface(S, dome)
    spots = ((0.22, -0.33, 0.96, 0.10), (-0.27, -0.36, 0.89, 0.085), (-0.12, -0.12, 1.12, 0.11), (0.40, 0.10, 0.93, 0.09),
             (-0.42, 0.10, 0.94, 0.075), (0.05, 0.36, 0.97, 0.10), (0.28, 0.16, 1.07, 0.06))
    for x, y, z, radius in spots:
        surface.spot((x, y, z), radius, M['spot'], "head", 0.016, 7)
    S.turn(start, (0, 0, 0.74), Matrix.Rotation(-0.2, 3, "X"))


def limbs(S, M):
    J = sculpt_body.joints(DATA['spec'])
    radii, mats = (0.068, 0.052, 0.042), (M['stem'], M['stem'], M['belt'], M['stem'])
    sculpt_body.arm(S, *sculpt_body.arm_points(J, 1), 1, radii, mats, 0.135, cuff=1.0)
    sculpt_body.armed_arm(S, *sculpt_body.arm_points(J, -1), -1, radii, mats, 0.145, (-0.25, -0.96, -0.12),
                          spear(S, M['wood'], M['cord'], M['steel'], 0.024))
    sculpt_body.legs(S, J, (0.085, 0.07, 0.056),
                     (M['stem'], M['stem'], M['boot']), 0.16, 0.2)


def parts(S, M):
    stem(S, M)
    cap(S, M)
    limbs(S, M)


def anims(arm):
    carry = {"upperarm.R": r(-0.2, 0, 0.15), "forearm.R": r(-0.5)}
    run = run_cycle(arm, "EN_mushroom_Run", stride=0.8, bounce=0.05, lean=0.1, swing=0.4, arms=carry)
    attack = animate(arm, "EN_mushroom_Attack", {
        0: carry,
        7: {"spine": r(-0.2, 0.2), "upperarm.R": r(0.7, 0, 0.3), "forearm.R": r(-0.9), "thigh.R": r(0.3),
            "upperarm.L": r(-0.8, 0, -0.2)},
        11: {"spine": r(0.45, -0.15), "upperarm.R": r(-0.6, 0, 0.2), "forearm.R": r(-0.35), "thigh.L": r(-0.5),
             "shin.L": r(0.4), "upperarm.L": r(0.5, 0, -0.2)},
        15: {"spine": r(0.35), "upperarm.R": r(-0.55, 0, 0.2), "forearm.R": r(-0.35)},
        ATTACK_FRAMES: carry}, loop=False)
    return run, attack
