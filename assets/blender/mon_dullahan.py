"""Dullahan: a headless knight with a violet flame in its collar, a tattered cape and a sword in the right hand."""
import sculpt_body
from enemy_rig import biped_spec, r, run_cycle, swing_attack
from sculpt import blend
from sculpt_face import Surface
from sculpt_parts import mirrored, pauldron, sheet
from sculpt_weapons import sword

DIM = dict(leg=0.42, torso=0.52, shoulder=0.3, arm=0.58, hip=0.13, head=0.15)
DATA = {"spec": biped_spec(**DIM) + [("cape", (0, 0.18, 0.96), (0, 0.24, 0.3), "spine")],
        "colors": {"armor": 0x4e4e6a, "plate": 0x75759e, "trim": 0x9c6ad4, "flame": (0x9450ff, 1.5),
                   "flame2": (0xe4c8ff, 2.0), "cape": 0x7e2a40, "lining": 0x561c30, "dark": 0x241838,
                   "steel": 0xaab2c8, "edge": 0xeef2fa, "hilt": 0x38304a}}


def torso(S, M):
    rings = [((0, 0.0, 0.36), 0.15, 0.125), ((0, 0.0, 0.45), 0.21, 0.165), ((0, 0.0, 0.52), 0.205, 0.16),
             ((0, 0.0, 0.59), 0.18, 0.145), ((0, -0.01, 0.73), 0.26, 0.19), ((0, 0.0, 0.87), 0.285, 0.18),
             ((0, 0.0, 0.94), 0.19, 0.14), ((0, 0.0, 0.97), 0.12, 0.11)]
    mats = [M['armor'], M['trim'], M['armor'], M['plate'], M['plate'], M['plate'], M['armor']]
    body = sculpt_body.torso(S, rings, mats, split=0.56, soft=0.12)
    surface = Surface(S, body)
    surface.decal([(0.0, 0.86), (0.085, 0.79), (0.0, 0.645), (-0.085, 0.79)], M['trim'], "spine", 0.012, 3)
    surface.decal([(0.0, 0.815), (0.032, 0.78), (0.0, 0.72), (-0.032, 0.78)], M['flame'], "spine", 0.022, 1)
    y = surface.at(0, 0.45).y
    S.hull(mirrored([(0.075, y - 0.02, 0.45), (0.055, y - 0.025, 0.28), (0.075, y + 0.025, 0.45), (0.055, y + 0.02, 0.28),
                     (0.0, y - 0.025, 0.23)]), M['plate'], "hips")


def flame(S, M):
    S.loft([((0, 0, 0.93), 0.135, 0.125), ((0, 0, 1.00), 0.165, 0.15), ((0, 0, 1.035), 0.14, 0.128)],
           9, [M['armor'], M['trim']], "spine")
    core = S.loft([((0, 0, 0.98), 0.10, 0.095), ((0, -0.01, 1.10), 0.155, 0.14), ((0.01, 0.0, 1.22), 0.13, 0.115),
                   ((-0.025, 0.02, 1.33), 0.065, 0.06), ((0.035, 0.03, 1.46), 0.006, 0.006)],
                  9, M['flame'], "head", jitter=0.08, seed=13, twist=True)
    for base, tip in (((0.09, 0.02, 1.12), (0.19, 0.05, 1.34)), ((-0.1, 0.02, 1.15), (-0.18, 0.04, 1.36)),
                      ((0.0, 0.08, 1.16), (0.02, 0.19, 1.37))):
        S.cone(base, tip, 0.06, M['flame'], "head", sides=4)
    face = Surface(S, core)
    for s in (-1, 1):
        face.decal([(s * 0.025, 1.125), (s * 0.1, 1.165), (s * 0.095, 1.11), (s * 0.04, 1.10)], M['dark'], "head", 0.014, 1)
        face.decal([(s * 0.05, 1.125), (s * 0.08, 1.14), (s * 0.072, 1.116)], M['flame2'], "head", 0.022, 1)


def cape(S, M):
    rows = [(0.93, 0.13, 0.20, "spine"), (0.68, 0.23, 0.26, blend("spine", "cape", 0.5)), (0.42, 0.27, 0.31, "cape")]
    points, weights = [], []
    for z, y, half, weight in rows:
        for x in (-half, 0.0, half):
            points.append((x, y, z))
            weights.append(weight)
    for x, z in ((-0.30, 0.22), (-0.15, 0.34), (0.0, 0.20), (0.16, 0.35), (0.30, 0.24)):
        points.append((x, 0.30, z))
        weights.append("cape")
    triangles = [(0, 3, 1), (1, 3, 4), (1, 4, 2), (2, 4, 5), (3, 6, 4), (4, 6, 7), (4, 7, 5), (5, 7, 8),
                 (6, 9, 10), (6, 10, 7), (7, 10, 11), (7, 11, 12), (7, 12, 8), (8, 12, 13)]
    sheet(S, points, triangles, 0.028, M['lining'], weights, back=M['cape'])


def limbs(S, M):
    J = sculpt_body.joints(DATA['spec'])
    radii, mats = (0.088, 0.064, 0.056), (M['plate'], M['armor'], M['trim'], M['plate'])
    sculpt_body.arm(S, *sculpt_body.arm_points(J, 1), 1, radii, mats, 0.165, cuff=1.0)
    sculpt_body.armed_arm(S, *sculpt_body.arm_points(J, -1), -1, radii, mats, 0.175, (-0.18, -0.88, 0.44),
                          sword(S, M['hilt'], M['trim'], M['steel'], M['edge'], 0.03))
    for s in (1, -1):
        weights = blend("spine", f"upperarm.{sculpt_body.SIDE[s]}", 0.4)
        pauldron(S, (s * 0.315, 0.0, 0.885), s, 0.13, M['plate'], M['trim'], weights)
        S.cone((s * 0.355, 0.0, 0.95), (s * 0.47, 0.0, 1.11), 0.042, M['trim'], weights)
        S.knob(J[f"shin.{sculpt_body.SIDE[s]}"][0], 0.082, M['trim'], f"shin.{sculpt_body.SIDE[s]}", (1, 1.1, 0.85))
    sculpt_body.legs(S, J, (0.105, 0.08, 0.068), (M['armor'], M['plate'], M['plate']), 0.19, 0.26)


def parts(S, M):
    torso(S, M)
    flame(S, M)
    cape(S, M)
    limbs(S, M)


def anims(arm):
    run = run_cycle(arm, "EN_dullahan_Run", stride=0.7, bounce=0.04, lean=0.12, swing=0.4,
                    arms={"upperarm.R": r(-0.35, 0, 0.2), "forearm.R": r(-0.7)})
    return run, swing_attack(arm, "EN_dullahan_Attack", lean=0.12)
