"""Ghost: one sheet from the curled tip to the wispy tail, a lantern hooked in the left fist."""
from mathutils import Vector

from enemy_rig import ATTACK_FRAMES, RUN_FRAMES, r
from lib import animate
from sculpt import blend
from sculpt_face import Surface, oval
from sculpt_hands import grip, open_hand

DATA = {"spec": [("root", (0, 0, 0), (0, 0.2, 0), None), ("body", (0, 0, 0.7), (0, 0, 1.4), "root"),
                 ("tail", (0, 0, 0.7), (0, 0.05, 0.15), "body"),
                 ("arm.L", (0.32, -0.05, 1.05), (0.55, -0.3, 0.8), "body"), ("arm.R", (-0.32, -0.05, 1.05), (-0.55, -0.3, 0.8), "body")],
        "colors": {"sheet": 0xdfeaff, "shade": 0xa9b9f0, "dark": 0x2a2050, "glow": (0x7ae0ff, 1.5),
                   "lamp": (0xffe08a, 2.0), "iron": 0x4a4660}}
HEM = blend("body", "tail", 0.5)


def shroud(S, M):
    rings = [((0.10, 0.17, 0.17), 0.015, 0.015, "tail"), ((0.02, 0.12, 0.27), 0.09, 0.08, "tail"),
             ((0, 0.07, 0.43), 0.22, 0.19, "tail"), ((0, 0.02, 0.62), 0.34, 0.30, "tail"), ((0, 0, 0.77), 0.40, 0.35, HEM),
             ((0, 0, 0.95), 0.43, 0.39, "body"), ((0, 0, 1.17), 0.41, 0.38, "body"), ((0, 0, 1.34), 0.30, 0.28, "body"),
             ((0.01, 0.02, 1.45), 0.13, 0.13, "body"), ((0.04, 0.08, 1.52), 0.02, 0.02, "body")]
    mats = [M['shade']] * 4 + [M['sheet']] * 5
    body = S.loft(rings, 11, mats, jitter=0.035, seed=11, twist=True)
    for x, y, top, drop in ((-0.30, -0.10, 0.70, 0.30), (-0.16, -0.22, 0.62, 0.27), (0.07, -0.25, 0.62, 0.33),
                            (0.27, -0.14, 0.68, 0.26), (0.31, 0.12, 0.68, 0.34), (-0.29, 0.16, 0.70, 0.28), (-0.05, 0.29, 0.62, 0.30)):
        S.cone((x * 0.86, y * 0.86, top), (x * 1.1, y * 1.1 + 0.05, top - drop), 0.11, M['shade'], "tail", sides=4)
    return body


def face(S, M, surface):
    for s in (-1, 1):
        surface.decal(oval(s * 0.145, 1.13, 0.082, 0.1), M['dark'], "body", 0.012)
        surface.decal(oval(s * 0.138, 1.115, 0.04, 0.048, 6), M['glow'], "body", 0.022, 1)
        surface.decal(oval(s * 0.152, 1.138, 0.012, 0.012, 4), M['shine'], "body", 0.03, 1)
    surface.brows((0.05, 1.245), (0.23, 1.30), M['dark'], "body", 0.032, 0.014)
    surface.decal([(-0.055, 0.99), (0.0, 1.005), (0.055, 0.99), (0.065, 0.91), (0.0, 0.87), (-0.065, 0.91)],
                  M['dark'], "body", 0.012)


def sleeve(S, M, s):
    bone = f"arm.{'L' if s > 0 else 'R'}"
    S.loft([((s * 0.28, -0.02, 1.05), 0.15, 0.13, "body"), ((s * 0.40, -0.14, 0.95), 0.10, 0.09, blend("body", bone, 0.7)),
            ((s * 0.49, -0.23, 0.87), 0.075, 0.07, bone), ((s * 0.54, -0.29, 0.81), 0.06, 0.055, bone)], 7, M['sheet'])


def lantern(S, M, centre):
    axis = Vector((0, -1, 0))
    for end in (-0.07, 0.07):
        S.loft([(centre + axis * end, 0.012, 0.012), (centre + Vector((0, 0, -0.16)), 0.012, 0.012)], 4, M['iron'], "arm.L")
    S.loft([(centre + axis * -0.085, 0.022, 0.022), (centre + axis * 0.085, 0.022, 0.022)], 5, M['iron'], "arm.L")
    base = centre + Vector((0, 0, -0.15))
    for rings, mat in ((((0.0, 0.02), (-0.04, 0.105), (-0.065, 0.085)), 'iron'),
                       (((-0.06, 0.07), (-0.13, 0.095), (-0.2, 0.07)), 'lamp'),
                       (((-0.195, 0.085), (-0.23, 0.09), (-0.255, 0.04)), 'iron')):
        S.loft([(base + Vector((0, 0, h)), rad, rad) for h, rad in rings], 6, M[mat], "arm.L")


def parts(S, M):
    face(S, M, Surface(S, shroud(S, M)))
    for s in (1, -1):
        sleeve(S, M, s)
    wrist = Vector((0.54, -0.29, 0.81))
    hold = wrist + Vector((0.065, -0.02, -0.05))
    lantern(S, M, hold)
    grip(S, hold, (0, -1, 0), wrist, 1, 0.16, M['sheet'], "arm.L", M['shade'])
    open_hand(S, (-0.54, -0.29, 0.81), (-0.55, -0.6, -0.58), -1, 0.15, M['sheet'], "arm.R")


def anims(arm):
    def pose(bob, sway, sq):
        return {"body": {'l': (0, bob, 0), 'r': (0.25, 0, sway * 0.3), 's': (1 + sq, 1 - sq, 1 + sq)},
                "tail": r(0.35, 0, sway), "arm.L": r(-0.4, 0, -0.2 + sway * 0.2), "arm.R": r(-0.4, 0, 0.2 + sway * 0.2)}
    run = animate(arm, "EN_ghost_Run", {0: pose(0, 0.3, 0.05), 6: pose(0.12, -0.3, -0.04), RUN_FRAMES: pose(0, 0.3, 0.05)},
                  loc_bones=("body",))
    attack = animate(arm, "EN_ghost_Attack", {
        0: pose(0, 0, 0),
        7: {"body": {'l': (0, 0.2, -0.2), 'r': (-0.35, 0, 0)}, "tail": r(-0.2), "arm.L": r(-1.6, 0, -0.5), "arm.R": r(-1.6, 0, 0.5)},
        11: {"body": {'l': (0, -0.05, 0.6), 'r': (0.6, 0, 0)}, "tail": r(0.8), "arm.L": r(-0.8, 0, 0.3), "arm.R": r(-0.8, 0, -0.3)},
        15: {"body": {'l': (0, 0, 0.4), 'r': (0.4, 0, 0)}, "tail": r(0.6)},
        ATTACK_FRAMES: pose(0, 0, 0)}, loop=False, loc_bones=("body",))
    return run, attack
