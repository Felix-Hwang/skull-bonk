"""Slime: one continuous jelly mass with a curled tip, no droplets or separate pieces."""
from enemy_rig import ATTACK_FRAMES, RUN_FRAMES
from lib import animate
from sculpt_face import Surface

DATA = {"spec": [("root", (0, 0, 0), (0, 0.2, 0), None), ("body", (0, 0, 0), (0, 0, 0.9), "root")],
        "colors": {"jelly": 0x55cf62, "light": 0x8fe88a, "dark": 0x1f5232, "pupil": 0x1c2a24, "eye": 0xfdfbef}}


def jelly(S, M):
    rings = [((0, 0, 0.000), 0.54, 0.50), ((0, 0, 0.055), 0.65, 0.60), ((0, 0, 0.20), 0.63, 0.58),
             ((0, 0, 0.42), 0.56, 0.52), ((0.005, 0, 0.62), 0.44, 0.41), ((0.02, 0.01, 0.78), 0.29, 0.27),
             ((0.06, 0.02, 0.89), 0.14, 0.13), ((0.13, 0.03, 0.955), 0.035, 0.035)]
    return S.loft(rings, 11, M['jelly'], "body", jitter=0.045, seed=7, twist=True,
                  paint=lambda c: M['light'] if c.x < -0.12 and c.y < 0.1 and 0.5 < c.z < 0.8 else None)


def face(S, M, surface):
    surface.eyes(0.19, 0.42, 0.095, 0.115, (M['eye'], M['pupil'], M['shine']), "body", 0.012)
    surface.brows((0.07, 0.537), (0.30, 0.617), M['dark'], "body", 0.043, 0.014)
    surface.decal([(-0.12, 0.255), (-0.05, 0.272), (0.05, 0.272), (0.12, 0.255), (0.07, 0.185), (0.0, 0.17), (-0.07, 0.185)],
                  M['dark'], "body", 0.012)
    surface.decal([(0.025, 0.268), (0.078, 0.262), (0.052, 0.215)], M['eye'], "body", 0.019, 1)


def parts(S, M):
    face(S, M, Surface(S, jelly(S, M)))


def anims(arm):
    squash, stretch = {'s': (1.25, 0.72, 1.25)}, {'s': (0.85, 1.25, 0.85)}
    run = animate(arm, "EN_slime_Run", {
        0: {"body": dict(squash, l=(0, 0, 0))}, 3: {"body": dict(stretch, l=(0, 0.45, 0.05), r=(0.15, 0, 0))},
        6: {"body": {'l': (0, 0.7, 0.1), 'r': (0.05, 0, 0)}}, 9: {"body": {'s': (0.9, 1.15, 0.9), 'l': (0, 0.3, 0.05)}},
        RUN_FRAMES: {"body": dict(squash, l=(0, 0, 0))}}, loc_bones=("body",))
    attack = animate(arm, "EN_slime_Attack", {
        0: {"body": {}}, 6: {"body": {'s': (1.4, 0.6, 1.4)}}, 10: {"body": dict(stretch, l=(0, 0.5, 0.6), r=(0.4, 0, 0))},
        14: {"body": {'s': (1.3, 0.75, 1.3), 'l': (0, 0, 0.4)}}, ATTACK_FRAMES: {"body": {}}}, loop=False, loc_bones=("body",))
    return run, attack
