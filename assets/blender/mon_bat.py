"""Bat: a round furry head-body with big ears; the wing membranes grow out of its flanks."""
from enemy_rig import ATTACK_FRAMES, RUN_FRAMES, r
from lib import animate
from sculpt import blend
from sculpt_face import Surface
from sculpt_parts import ear, sheet

DATA = {"spec": [("root", (0, 0, 0), (0, 0.2, 0), None), ("body", (0, 0, 0.6), (0, 0, 1.05), "root"),
                 ("wing.L", (0.15, 0, 0.88), (0.95, 0, 0.88), "body"), ("wing.R", (-0.15, 0, 0.88), (-0.95, 0, 0.88), "body")],
        "colors": {"fur": 0x6a48a8, "belly": 0x9a7ad0, "wing": 0x4a2f8a, "wing2": 0x573a9c, "bone": 0x8a68c8,
                   "ear": 0xf08ab4, "pupil": 0xd8284a, "eye": 0xfff4d8, "dark": 0x2a1840, "fang": 0xfff8ea}}


def body(S, M):
    rings = [((0, 0.03, 0.53), 0.07, 0.07), ((0, 0.02, 0.60), 0.19, 0.17), ((0, 0, 0.70), 0.27, 0.24),
             ((0, 0, 0.84), 0.31, 0.28), ((0, 0, 0.98), 0.28, 0.25), ((0, 0.01, 1.08), 0.18, 0.17), ((0, 0.01, 1.13), 0.05, 0.05)]
    return S.loft(rings, 11, M['fur'], "body", jitter=0.035, seed=4, twist=True,
                  paint=lambda c: M['belly'] if c.y < -0.12 and c.z < 0.74 and abs(c.x) < 0.18 else None)


def face(S, M, surface):
    surface.eyes(0.115, 0.89, 0.072, 0.078, (M['eye'], M['pupil'], M['shine']), "body", 0.012)
    surface.brows((0.035, 0.972), (0.19, 1.022), M['dark'], "body", 0.028, 0.014)
    surface.decal([(-0.09, 0.765), (0.0, 0.775), (0.09, 0.765), (0.045, 0.715), (-0.045, 0.715)], M['dark'], "body", 0.012, 1)
    for s in (-1, 1):
        surface.decal([(s * 0.03, 0.766), (s * 0.075, 0.762), (s * 0.052, 0.69)], M['fang'], "body", 0.02, 1)
    surface.decal([(-0.032, 0.822), (0.032, 0.822), (0.0, 0.788)], M['ear'], "body", 0.014, 1)
    rim = [(0.07, -0.05, 1.04), (0.12, -0.03, 1.18), (0.27, 0.02, 1.38), (0.29, 0.0, 1.17), (0.25, -0.05, 0.99)]
    for s in (1, -1):
        ear(S, s, rim, M['fur'], M['ear'], "body", 0.075)


def wing(S, M, s):
    bone = f"wing.{'L' if s > 0 else 'R'}"
    root = blend("body", bone, 0.25)
    points = [(0.20, 0.97), (0.48, 1.03), (0.97, 0.93), (0.88, 0.62), (0.74, 0.72), (0.60, 0.50), (0.45, 0.66),
              (0.30, 0.53), (0.19, 0.66)]
    triangles = [(0, 8, 1), (8, 6, 1), (8, 7, 6), (6, 5, 4), (6, 4, 1), (4, 2, 1), (4, 3, 2)]
    weights = [root if i in (0, 8) else bone for i in range(len(points))]
    if s < 0:
        triangles = [t[::-1] for t in triangles]
    sheet(S, [(s * x, 0.03, z) for x, z in points], triangles, 0.016, M['wing'], weights)
    S.loft([((s * 0.18, 0.0, 0.92), 0.06, 0.06, blend("body", bone, 0.2)), ((s * 0.48, 0.01, 1.03), 0.038, 0.038, bone),
            ((s * 0.97, 0.02, 0.93), 0.012, 0.012, bone)], 5, M['bone'])
    for tip_x, tip_z in ((0.88, 0.62), (0.60, 0.50)):
        S.loft([((s * 0.48, 0.015, 1.02), 0.022, 0.022), ((s * tip_x, 0.03, tip_z), 0.007, 0.007)], 4, M['bone'], bone)
    S.cone((s * 0.48, -0.01, 1.04), (s * 0.50, -0.08, 1.12), 0.028, M['fang'], bone)


def feet(S, M):
    for s in (1, -1):
        S.loft([((s * 0.09, 0.0, 0.62), 0.045, 0.045), ((s * 0.1, -0.02, 0.48), 0.028, 0.028)], 5, M['bone'], "body")
        for dx in (-0.025, 0.025):
            S.cone((s * 0.1 + dx * 0.5, -0.025, 0.49), (s * 0.1 + dx, -0.07, 0.42), 0.018, M['fang'], "body")


def parts(S, M):
    face(S, M, Surface(S, body(S, M)))
    for s in (1, -1):
        wing(S, M, s)
    feet(S, M)


def anims(arm):
    up, down = r(0.9), r(-0.6)
    run = animate(arm, "EN_bat_Run", {
        0: {"wing.L": up, "wing.R": up, "body": {'l': (0, -0.05, 0), 's': (1.06, 0.92, 1.06)}},
        6: {"wing.L": down, "wing.R": down, "body": {'l': (0, 0.08, 0), 'r': (0.1, 0, 0), 's': (0.95, 1.07, 0.95)}},
        RUN_FRAMES: {"wing.L": up, "wing.R": up, "body": {'l': (0, -0.05, 0), 's': (1.06, 0.92, 1.06)}}}, loc_bones=("body",))
    attack = animate(arm, "EN_bat_Attack", {
        0: {"wing.L": up, "wing.R": up, "body": {}},
        6: {"wing.L": r(1.2), "wing.R": r(1.2), "body": {'r': (-0.4, 0, 0), 'l': (0, 0.15, -0.1)}},
        11: {"wing.L": r(-0.9), "wing.R": r(-0.9), "body": {'r': (0.7, 0, 0), 'l': (0, -0.15, 0.55)}},
        15: {"wing.L": r(-0.3), "wing.R": r(-0.3), "body": {'r': (0.3, 0, 0), 'l': (0, 0, 0.3)}},
        ATTACK_FRAMES: {"wing.L": up, "wing.R": up, "body": {}}}, loop=False, loc_bones=("body",))
    return run, attack
