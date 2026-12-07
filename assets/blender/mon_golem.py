"""Golem: stacked boulders joined by stone limbs, a glowing core and crystals growing from its back."""
from mathutils import Vector

import sculpt_body
from enemy_rig import biped_spec, run_cycle, swing_attack
from sculpt import blend
from sculpt_face import Surface, oval
from sculpt_parts import mirrored, rock

DIM = dict(leg=0.4, torso=0.56, shoulder=0.46, arm=0.78, hip=0.2, head=0.26, lean=0.1)
DATA = {"spec": biped_spec(**DIM),
        "colors": {"stone": 0x9d9db2, "stone2": 0x7f7f98, "moss": 0x6cae46, "core": (0xff8a2c, 1.4),
                   "dark": 0x332e42, "glow": (0xffc86a, 2.0)}}


def torso(S, M):
    rock(S, (0, -0.04, 0.77), (0.44, 0.33, 0.30), M['stone'], "spine", 3, M['moss'], count=28)
    rock(S, (0, 0.0, 0.46), (0.28, 0.23, 0.16), M['stone2'], blend("hips", "spine", 0.25), 5)
    S.hull([(0, -0.47, 0.78), (0.09, -0.39, 0.85), (-0.09, -0.39, 0.85), (0.11, -0.39, 0.73), (-0.11, -0.39, 0.73),
            (0, -0.39, 0.64), (0, -0.39, 0.92), (0, -0.28, 0.78)], M['core'], "spine")
    for base, tip, width in (((0.02, 0.2, 0.93), (0.05, 0.44, 1.38), 0.12), ((0.2, 0.2, 0.9), (0.42, 0.38, 1.17), 0.09),
                             ((-0.2, 0.2, 0.9), (-0.4, 0.4, 1.12), 0.085)):
        S.cone(base, tip, width, M['core'], "spine", sides=5)


def head(S, M):
    skull = rock(S, (0, -0.24, 1.10), (0.21, 0.19, 0.17), M['stone'], "head", 6, jitter=0.08, count=24)
    brow = S.hull(mirrored([(0.22, -0.40, 1.16), (0.20, -0.44, 1.19), (0.0, -0.47, 1.17), (0.19, -0.36, 1.23),
                            (0.0, -0.40, 1.25), (0.2, -0.28, 1.17), (0.0, -0.3, 1.14)]), M['stone2'], "head")
    rock(S, (0, -0.33, 0.97), (0.18, 0.13, 0.08), M['stone2'], "head", 9, jitter=0.1)
    face = Surface(S, skull, brow)
    for s in (-1, 1):
        face.decal(oval(s * 0.092, 1.10, 0.058, 0.045, 6), M['dark'], "head", 0.014, 2)
        face.decal(oval(s * 0.088, 1.095, 0.03, 0.026, 6), M['glow'], "head", 0.026, 1)


def arm(S, M, J, s):
    n = sculpt_body.SIDE[s]
    upper, fore = f"upperarm.{n}", f"forearm.{n}"
    shoulder, elbow, wrist = sculpt_body.arm_points(J, s)
    rock(S, shoulder + Vector((s * 0.03, 0.0, 0.03)), (0.2, 0.19, 0.17), M['stone2'], blend("spine", upper, 0.5), 10 + s, M['moss'])
    S.loft([(shoulder, 0.11, 0.11), (shoulder.lerp(elbow, 0.5), 0.125, 0.125), (elbow, 0.095, 0.095)],
           6, M['stone'], upper, jitter=0.12, seed=21 + s)
    S.knob(elbow, 0.115, M['stone2'], blend(upper, fore, 0.5))
    S.loft([(elbow, 0.095, 0.095), (elbow.lerp(wrist, 0.35), 0.15, 0.15), (elbow.lerp(wrist, 0.75), 0.17, 0.17),
            (wrist, 0.12, 0.12)], 7, M['stone'], fore, jitter=0.1, seed=31 + s)
    fist = wrist + Vector((s * 0.01, -0.02, 0.03))
    rock(S, fist, (0.17, 0.18, 0.15), M['stone2'], fore, 14 + s, jitter=0.12)
    for dx in (-0.085, 0.0, 0.085):
        rock(S, fist + Vector((dx, -0.16, -0.05)), (0.055, 0.065, 0.075), M['stone'], fore, 40 + s, count=14, jitter=0.1)


def legs(S, M, J):
    for s, n in sculpt_body.SIDE.items():
        hip, knee, ankle = J[f"thigh.{n}"][0], J[f"shin.{n}"][0], J[f"shin.{n}"][1]
        S.knob(hip, 0.14, M['stone2'], f"thigh.{n}")
        S.loft([(hip, 0.12, 0.12), (hip.lerp(knee, 0.55), 0.135, 0.135), (knee, 0.105, 0.105)],
               6, M['stone'], f"thigh.{n}", jitter=0.1, seed=51 + s)
        S.knob(knee, 0.12, M['stone2'], blend(f"thigh.{n}", f"shin.{n}", 0.5))
        S.loft([(knee, 0.105, 0.105), (knee.lerp(ankle, 0.5), 0.13, 0.13), (ankle, 0.1, 0.1)],
               6, M['stone'], f"shin.{n}", jitter=0.1, seed=61 + s)
        sculpt_body.boot(S, ankle.x * 1.05, ankle + Vector((0, 0, 0.03)), 0.27, 0.32, M['stone2'], f"shin.{n}")


def parts(S, M):
    J = sculpt_body.joints(DATA['spec'])
    torso(S, M)
    head(S, M)
    for s in (1, -1):
        arm(S, M, J, s)
    legs(S, M, J)


def anims(arm_object):
    run = run_cycle(arm_object, "EN_golem_Run", stride=0.4, bounce=0.06, lean=0.15, swing=0.35)
    return run, swing_attack(arm_object, "EN_golem_Attack", both=True, lean=0.15)
