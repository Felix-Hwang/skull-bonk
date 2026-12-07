"""Goblin raider: red bandana, cupped ears, vest and a cleaver in the right hand."""
import sculpt_body
from enemy_rig import biped_spec, r, run_cycle, swing_attack
from sculpt_face import Surface
from sculpt_parts import ear, mirrored
from sculpt_weapons import cleaver

DIM = dict(leg=0.3, torso=0.36, shoulder=0.2, arm=0.36, hip=0.1, head=0.36)
DATA = {"spec": biped_spec(**DIM),
        "colors": {"skin": 0x7cc24a, "skin2": 0x69aa3d, "ear": 0xe58a86, "vest": 0x9c6236, "lapel": 0x7d4a26,
                   "pants": 0x6d4d34, "belt": 0x3f2b20, "boot": 0x57382a, "red": 0xd1453b, "gold": 0xecbb4c,
                   "eye": 0xffe36b, "pupil": 0x211a24, "brow": 0x2e5420, "mouth": 0x33481f, "tooth": 0xfff5e0,
                   "wood": 0x7e4c2e, "steel": 0x8d95a8, "edge": 0xdde3ee}}
Z = 0.88


def head(S, M):
    band = Z + 0.115
    pts = mirrored([
        (0.00, -0.04, Z + 0.295), (0.15, -0.07, Z + 0.27), (0.13, 0.13, Z + 0.25), (0.00, 0.20, Z + 0.24),
        (0.25, -0.12, band), (0.10, -0.255, band), (0.29, 0.04, band), (0.20, 0.20, band), (0.00, 0.28, band),
        (0.31, -0.07, Z), (0.14, -0.265, Z + 0.035), (0.00, -0.28, Z + 0.05), (0.27, 0.15, Z - 0.02), (0.00, 0.27, Z - 0.04),
        (0.25, -0.15, Z - 0.11), (0.10, -0.27, Z - 0.12), (0.19, 0.12, Z - 0.17),
        (0.12, -0.20, Z - 0.225), (0.00, -0.23, Z - 0.245), (0.00, 0.14, Z - 0.21)])
    skull = S.hull(pts, M['skin'], "head", paint=lambda c, vs: M['red'] if min(v.z for v in vs) >= band - 0.001 else None)
    face(S, M, Surface(S, skull))
    rim = [(0.25, -0.04, Z - 0.07), (0.27, -0.02, Z + 0.08), (0.45, 0.0, Z + 0.13), (0.66, 0.05, Z + 0.19),
           (0.52, 0.01, Z + 0.02), (0.40, -0.02, Z - 0.065)]
    for s in (1, -1):
        ear(S, s, rim, M['skin'], M['ear'], "head")


def face(S, M, surface):
    surface.eyes(0.125, Z + 0.012, 0.062, 0.062, (M['eye'], M['pupil'], M['shine']), "head")
    surface.brows((0.047, Z + 0.057), (0.208, Z + 0.103), M['brow'], "head", 0.03)
    surface.decal([(-0.12, Z - 0.13), (0.0, Z - 0.145), (0.12, Z - 0.13), (0.07, Z - 0.175), (-0.07, Z - 0.175)],
                  M['mouth'], "head", 0.008, 1)
    for s in (-1, 1):
        surface.decal([(s * 0.052, Z - 0.17), (s * 0.095, Z - 0.165), (s * 0.075, Z - 0.115)], M['tooth'], "head", 0.016, 1)
    front = surface.at(0, Z - 0.03).y
    S.hull(mirrored([(0.0, front - 0.10, Z - 0.055), (0.035, front + 0.02, Z + 0.02), (0.07, front + 0.01, Z - 0.075),
                     (0.0, front - 0.055, Z - 0.095), (0.0, front + 0.01, Z + 0.04)]), M['skin2'], "head")


def torso(S, M):
    rings = [((0, 0.0, 0.26), 0.13, 0.105), ((0, 0.0, 0.335), 0.185, 0.145), ((0, 0.0, 0.385), 0.183, 0.142),
             ((0, -0.005, 0.50), 0.192, 0.152), ((0, 0.0, 0.62), 0.205, 0.140), ((0, 0.0, 0.70), 0.10, 0.09)]
    body = sculpt_body.torso(S, rings, [M['pants'], M['belt'], M['vest'], M['vest'], M['vest']], split=0.42, soft=0.14)
    surface = Surface(S, body)
    surface.decal([(-0.085, 0.655), (0.085, 0.655), (0.012, 0.475), (-0.012, 0.475)], M['skin'], "spine", 0.007, 3)
    for s in (-1, 1):
        surface.decal([(s * 0.085, 0.655), (s * 0.115, 0.645), (s * 0.03, 0.45), (s * 0.012, 0.475)],
                      M['lapel'], "spine", 0.012, 2)
    surface.decal([(-0.045, 0.385), (0.045, 0.385), (0.045, 0.335), (-0.045, 0.335)], M['gold'], "hips", 0.012, 1)


def limbs(S, M):
    J = sculpt_body.joints(DATA['spec'])
    radii, mats = (0.078, 0.058, 0.045), (M['vest'], M['skin'], M['belt'], M['skin'])
    sculpt_body.arm(S, *sculpt_body.arm_points(J, 1), 1, radii, mats, 0.145, cuff=1.0)
    sculpt_body.armed_arm(S, *sculpt_body.arm_points(J, -1), -1, radii, mats, 0.15, (-0.2, -0.9, 0.38),
                          cleaver(S, M['wood'], M['gold'], M['steel'], M['edge'], 0.027), shade=M['skin2'])
    sculpt_body.legs(S, J, (0.092, 0.07, 0.056),
                     (M['pants'], M['skin'], M['boot']), 0.17, 0.21)


def parts(S, M):
    head(S, M)
    torso(S, M)
    limbs(S, M)


def anims(arm):
    run = run_cycle(arm, "EN_goblin_Run", stride=0.75, bounce=0.06, lean=0.18, swing=0.5,
                    arms={"upperarm.R": r(-0.5, 0, 0.1), "forearm.R": r(-0.5)})
    return run, swing_attack(arm, "EN_goblin_Attack", lean=0.18, flare=0.75, cock=-1.8)
