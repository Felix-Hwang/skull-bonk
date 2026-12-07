"""Bone arms and legs: each long bone swells into its joints, and a ball sits on every pivot."""
from mathutils import Vector

from sculpt import blend

SIDE = {1: "L", -1: "R"}


def long_bone(S, a, b, radii, mat, bone, sides=6):
    a, b = Vector(a), Vector(b)
    r_a, r_mid, r_b = radii
    S.loft([(a, r_a, r_a), (a.lerp(b, 0.16), r_a * 0.9, r_a * 0.9), (a.lerp(b, 0.5), r_mid, r_mid),
            (a.lerp(b, 0.84), r_b * 0.9, r_b * 0.9), (b, r_b, r_b)], sides, mat, bone)


def hand(S, M, wrist, side, bone):
    w = Vector(wrist)
    pts = [w + Vector((x, y, z)) for x, y, z in (
        (-0.045, -0.035, 0.0), (0.045, -0.035, 0.0), (-0.045, 0.035, 0.0), (0.045, 0.035, 0.0),
        (-0.04, -0.065, -0.09), (0.04, -0.065, -0.09), (-0.038, 0.045, -0.085), (0.038, 0.045, -0.085))]
    S.hull(pts, M['bone'], bone)
    for dy in (-0.046, -0.008, 0.030):
        base = w + Vector((0, dy, -0.075))
        S.loft([(base, 0.022, 0.022), (base + Vector((0, -0.012, -0.055)), 0.019, 0.019),
                (base + Vector((-side * 0.02, -0.03, -0.095)), 0.009, 0.009)], 5, M['bone'], bone)
    base = w + Vector((-side * 0.025, -0.045, -0.03))
    S.loft([(base, 0.022, 0.022), (base + Vector((-side * 0.025, -0.035, -0.045)), 0.012, 0.012)], 5, M['bone'], bone)


def arms(S, M):
    for s in (1, -1):
        n = SIDE[s]
        shoulder, elbow, wrist = (s * 0.33, 0.0, 1.63), (s * 0.37, 0.0, 1.33), (s * 0.39, -0.02, 1.06)
        S.knob(shoulder, 0.085, M['shade'], f"upperarm.{n}")
        long_bone(S, shoulder, elbow, (0.068, 0.046, 0.058), M['bone'], f"upperarm.{n}")
        S.knob(elbow, 0.058, M['shade'], blend(f"upperarm.{n}", f"forearm.{n}", 0.5))
        long_bone(S, elbow, wrist, (0.058, 0.042, 0.052), M['bone'], f"forearm.{n}")
        S.knob(wrist, 0.046, M['shade'], f"hand.{n}")
        hand(S, M, wrist, s, f"hand.{n}")


def foot(S, M, ankle, bone):
    a = Vector(ankle)
    pts = [(-0.095, -0.21, 0.0), (0.095, -0.21, 0.0), (-0.07, 0.09, 0.0), (0.07, 0.09, 0.0), (-0.08, -0.2, 0.055),
           (0.08, -0.2, 0.055), (-0.062, -0.05, 0.13), (0.062, -0.05, 0.13), (-0.055, 0.065, 0.14), (0.055, 0.065, 0.14)]
    S.hull([Vector((a.x + x, y, z + 0.005)) for x, y, z in pts], M['bone'], bone)


def legs(S, M):
    for s in (1, -1):
        n = SIDE[s]
        hip, knee, ankle = (s * 0.145, 0.0, 0.92), (s * 0.15, 0.0, 0.50), (s * 0.15, 0.02, 0.115)
        S.knob(hip, 0.088, M['shade'], f"thigh.{n}")
        long_bone(S, hip, knee, (0.082, 0.058, 0.074), M['bone'], f"thigh.{n}")
        S.knob(knee, 0.074, M['shade'], blend(f"thigh.{n}", f"shin.{n}", 0.5))
        long_bone(S, knee, ankle, (0.07, 0.05, 0.062), M['bone'], f"shin.{n}")
        S.knob(ankle, 0.056, M['shade'], f"foot.{n}")
        foot(S, M, ankle, f"foot.{n}")
