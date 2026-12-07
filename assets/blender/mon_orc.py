"""Orc: horned iron helmet, spiked pauldrons, tusks and a double axe in the right hand."""
import sculpt_body
from enemy_rig import biped_spec, r, run_cycle, swing_attack
from sculpt import blend
from sculpt_face import Surface
from sculpt_parts import ear, horn, mirrored, pauldron
from sculpt_weapons import axe

DIM = dict(leg=0.38, torso=0.5, shoulder=0.38, arm=0.58, hip=0.16, head=0.3)
DATA = {"spec": biped_spec(**DIM),
        "colors": {"skin": 0x7cae3a, "skin2": 0x679230, "ear": 0xc87a70, "armor": 0x5a5c74, "plate": 0x777a94,
                   "trim": 0xdca445, "leather": 0x6e4a32, "boot": 0x46302a, "horn": 0xeee2c4, "tusk": 0xfff4e0,
                   "eye": 0xff6a4a, "pupil": 0x2a1010, "brow": 0x2c4416, "mouth": 0x33441a,
                   "wood": 0x6a452e, "steel": 0x9098ac, "edge": 0xdde3ee}}
Z = 1.12


def torso(S, M):
    rings = [((0, 0.0, 0.31), 0.20, 0.16), ((0, 0.0, 0.42), 0.27, 0.21), ((0, 0.0, 0.50), 0.26, 0.20),
             ((0, -0.01, 0.62), 0.31, 0.235), ((0, -0.01, 0.76), 0.40, 0.255), ((0, 0.0, 0.88), 0.37, 0.215),
             ((0, 0.0, 0.94), 0.19, 0.155)]
    mats = [M['leather'], M['boot'], M['armor'], M['armor'], M['armor'], M['trim']]
    body = sculpt_body.torso(S, rings, mats, split=0.52, soft=0.14)
    surface = Surface(S, body)
    surface.decal([(-0.2, 0.85), (0.2, 0.85), (0.22, 0.72), (0.0, 0.60), (-0.22, 0.72)], M['plate'], "spine", 0.012, 3)
    surface.decal([(0.0, 0.815), (0.055, 0.755), (0.0, 0.67), (-0.055, 0.755)], M['trim'], "spine", 0.022, 1)
    surface.decal([(-0.07, 0.505), (0.07, 0.505), (0.07, 0.42), (-0.07, 0.42)], M['trim'], "hips", 0.016, 1)
    y = surface.at(0, 0.42).y
    S.hull(mirrored([(0.09, y - 0.015, 0.425), (0.065, y - 0.02, 0.22), (0.09, y + 0.03, 0.425), (0.065, y + 0.02, 0.22),
                     (0.0, y - 0.02, 0.18)]), M['leather'], "hips")


def head(S, M):
    band = Z + 0.09
    skull = S.hull(mirrored([
        (0.0, -0.04, Z + 0.28), (0.17, -0.08, Z + 0.24), (0.15, 0.13, Z + 0.23), (0.0, 0.2, Z + 0.22),
        (0.26, -0.17, band), (0.11, -0.28, band), (0.30, 0.04, band), (0.2, 0.2, band), (0.0, 0.26, band),
        (0.29, -0.12, Z - 0.02), (0.13, -0.27, Z + 0.0), (0.26, 0.13, Z - 0.05), (0.0, 0.24, Z - 0.05),
        (0.27, -0.18, Z - 0.13), (0.17, -0.31, Z - 0.13), (0.0, -0.33, Z - 0.12), (0.18, -0.25, Z - 0.23),
        (0.0, -0.27, Z - 0.25), (0.19, 0.06, Z - 0.2)]),
        M['skin'], "head", paint=lambda c, vs: M['armor'] if min(v.z for v in vs) >= band - 0.001 else None)
    face = Surface(S, skull)
    face.decal([(-0.27, band + 0.03), (0.27, band + 0.03), (0.27, band - 0.02), (-0.27, band - 0.02)], M['trim'], "head", 0.014, 2)
    face.eyes(0.12, Z + 0.01, 0.048, 0.04, (M['eye'], M['pupil'], M['shine']), "head")
    face.brows((0.035, Z + 0.035), (0.21, Z + 0.07), M['brow'], "head", 0.03, 0.016)
    face.decal([(-0.15, Z - 0.13), (0.0, Z - 0.12), (0.15, Z - 0.13), (0.1, Z - 0.17), (-0.1, Z - 0.17)],
               M['mouth'], "head", 0.009, 1)
    front = face.at(0, Z - 0.05).y
    S.hull(mirrored([(0.0, front - 0.07, Z - 0.06), (0.075, front + 0.01, Z - 0.075), (0.035, front + 0.02, Z + 0.015),
                     (0.0, front - 0.03, Z + 0.015)]), M['skin2'], "head")
    rim = [(0.27, -0.06, Z - 0.1), (0.29, -0.04, Z + 0.02), (0.44, -0.01, Z + 0.07), (0.41, -0.03, Z - 0.05),
           (0.33, -0.05, Z - 0.1)]
    for s in (1, -1):
        horn(S, [(s * 0.11, -0.30, Z - 0.17), (s * 0.135, -0.37, Z - 0.1), (s * 0.14, -0.37, Z - 0.02)], 0.036, M['tusk'], "head")
        horn(S, [(s * 0.20, -0.02, Z + 0.17), (s * 0.30, -0.03, Z + 0.22), (s * 0.35, -0.07, Z + 0.31),
                 (s * 0.34, -0.11, Z + 0.42)], 0.07, M['horn'], "head")
        ear(S, s, rim, M['skin'], M['ear'], "head", 0.06)


def limbs(S, M):
    J = sculpt_body.joints(DATA['spec'])
    radii, mats = (0.115, 0.088, 0.07), (M['skin'], M['skin'], M['leather'], M['skin2'])
    sculpt_body.arm(S, *sculpt_body.arm_points(J, 1), 1, radii, mats, 0.19, cuff=1.0)
    sculpt_body.armed_arm(S, *sculpt_body.arm_points(J, -1), -1, radii, mats, 0.2, (-0.18, -0.9, 0.4),
                          axe(S, M['wood'], M['leather'], M['steel'], M['edge'], 0.035))
    for s in (1, -1):
        n = sculpt_body.SIDE[s]
        weights = blend("spine", f"upperarm.{n}", 0.4)
        pauldron(S, (s * 0.40, 0.0, 0.86), s, 0.155, M['plate'], M['trim'], weights)
        S.cone((s * 0.45, 0.0, 0.93), (s * 0.55, 0.0, 1.07), 0.05, M['horn'], weights)
    sculpt_body.legs(S, J, (0.13, 0.1, 0.082), (M['leather'], M['leather'], M['boot']), 0.22, 0.28)


def parts(S, M):
    torso(S, M)
    head(S, M)
    limbs(S, M)


def anims(arm):
    run = run_cycle(arm, "EN_orc_Run", stride=0.65, bounce=0.05, lean=0.18, swing=0.55,
                    arms={"upperarm.R": r(-0.4, 0, 0.25), "forearm.R": r(-0.6)})
    return run, swing_attack(arm, "EN_orc_Attack", lean=0.18, flare=0.8, cock=-1.75)
