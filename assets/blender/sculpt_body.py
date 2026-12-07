"""Torso and limbs as continuous skins placed on a biped's bone positions."""
from mathutils import Vector

from sculpt import blend
from sculpt_hands import grip

SIDE = {1: "L", -1: "R"}
FRONT = Vector((0, -1, 0))


def joints(spec):
    return {name: (Vector(head), Vector(tail)) for name, head, tail, _ in spec}


def arm_points(J, side):
    n = SIDE[side]
    return J[f"upperarm.{n}"][0], J[f"forearm.{n}"][0], J[f"forearm.{n}"][1]


def torso(S, rings, mats, split, sides=10, soft=0.08, **kw):
    """rings: (centre, rx, ry). Vertices follow hips below 'split', spine above, and share them in between."""
    weighted = []
    for centre, rx, ry in rings:
        t = min(max((centre[2] - split) / soft + 0.5, 0.0), 1.0)
        weighted.append((centre, rx, ry, blend("hips", "spine", t)))
    return S.loft(weighted, sides, mats, **kw)


def arm(S, shoulder, elbow, wrist, side, radii, mats, hand_size, hand="fist", cuff=0.0, bones=None, sides=7,
        hand_bone=None):
    """Shoulder ball, then one skin from shoulder through elbow and wrist into a loose hand.

    radii = (shoulder, elbow, wrist). mats = (sleeve, skin, cuff, hand). hand: "fist" or None (a grip follows)."""
    upper, fore = bones or (f"upperarm.{SIDE[side]}", f"forearm.{SIDE[side]}")
    fist = hand_bone or fore
    sleeve, skin, band, palm = mats
    r0, r1, r2 = radii
    s, e, w = Vector(shoulder), Vector(elbow), Vector(wrist)
    S.knob(s, r0 * 1.12, sleeve, upper)
    rings = [(s, r0, r0, upper), (s.lerp(e, 0.45), (r0 + r1) / 2, (r0 + r1) / 2, upper),
             (s.lerp(e, 0.84), r1 * 1.02, r1 * 1.02, upper), (e.lerp(w, 0.02), r1, r1, blend(upper, fore, 0.5)),
             (e.lerp(w, 0.22), r1 * 1.1, r1 * 1.1, fore), (e.lerp(w, 0.72), r2 * 1.12, r2 * 1.12, fore), (w, r2, r2, fore)]
    bands = [sleeve, skin, skin, skin, skin, band if cuff else skin]
    if hand == "fist":
        along = (w - e).normalized()
        h = hand_size
        for dist, r in ((0.2, 0.46), (0.58, 0.48), (0.84, 0.30)):
            rings.append((w + along * (h * dist), h * r, h * r, fist))
            bands.append(palm)
    S.loft(rings, sides, bands, twist=False)
    if hand == "fist":
        along = (w - e).normalized()
        base = w + along * (hand_size * 0.18) + FRONT * (hand_size * 0.34)
        tip = w + along * (hand_size * 0.62) + FRONT * (hand_size * 0.46) - Vector((side * hand_size * 0.18, 0, 0))
        t = hand_size * 0.18
        S.loft([(base, t, t), (base.lerp(tip, 0.6), t * 0.9, t * 0.9), (tip, t * 0.55, t * 0.55)], 5, palm, fist)


def armed_arm(S, shoulder, elbow, wrist, side, radii, mats, hand_size, axis, weapon, cuff=1.0, hold_bone=None,
              shade=None, bones=None):
    """An arm whose hand closes round a handle. The hand hangs just past the wrist; weapon(centre, axis, bone) adds it."""
    upper, lower = bones or (f"upperarm.{SIDE[side]}", f"forearm.{SIDE[side]}")
    s, e, w = Vector(shoulder), Vector(elbow), Vector(wrist)
    arm(S, s, e, w, side, radii, mats, hand_size, hand=None, cuff=cuff, bones=(upper, lower))
    along = (w - e).normalized()
    centre = w + along * (hand_size * 0.42) + FRONT * (hand_size * 0.3)
    bone = hold_bone or lower
    axis = Vector(axis).normalized()
    start = len(S.bm.verts)
    weapon(centre, axis, bone)
    S.held.append((start, len(S.bm.verts)))
    grip(S, centre, axis, w, side, hand_size, mats[3], bone, shade)
    return centre


def leg(S, hip, knee, ankle, side, radii, mats, bones=None, sides=7):
    """Hip ball and one skin down to the ankle. radii = (hip, knee, ankle), mats = (pants, shin, boot)."""
    thigh, shin = bones or (f"thigh.{SIDE[side]}", f"shin.{SIDE[side]}")
    pants, calf, boot = mats
    r0, r1, r2 = radii
    h, k, a = Vector(hip), Vector(knee), Vector(ankle)
    S.knob(h, r0 * 1.08, pants, thigh)
    rings = [(h, r0, r0, thigh), (h.lerp(k, 0.5), (r0 + r1) / 2, (r0 + r1) / 2, thigh), (h.lerp(k, 0.86), r1, r1, thigh),
             (k, r1 * 0.98, r1 * 0.98, blend(thigh, shin, 0.5)), (k.lerp(a, 0.18), r1, r1, shin),
             (k.lerp(a, 0.55), r2 * 1.15, r2 * 1.15, shin), (a, r2, r2, shin)]
    S.loft(rings, sides, [pants, pants, pants, pants, calf, boot])


def legs(S, J, radii, mats, width, length):
    """Both legs with their boots, on a biped rig."""
    for side, n in SIDE.items():
        ankle = J[f"shin.{n}"][1]
        leg(S, J[f"thigh.{n}"][0], J[f"shin.{n}"][0], ankle, side, radii, mats)
        boot(S, ankle.x * 1.04, ankle, width, length, mats[2], f"shin.{n}")


def boot(S, x, ankle, width, length, mat, weights, floor=0.0):
    """A wedge foot that swallows the ankle."""
    w, top = width / 2, ankle.z + width * 0.32
    pts = [(-w, -length * 0.7, floor), (w, -length * 0.7, floor), (-w * 0.9, length * 0.35, floor), (w * 0.9, length * 0.35, floor),
           (-w * 0.85, -length * 0.72, floor + (top - floor) * 0.45), (w * 0.85, -length * 0.72, floor + (top - floor) * 0.45),
           (-w * 0.8, -length * 0.18, top), (w * 0.8, -length * 0.18, top), (-w * 0.75, length * 0.3, top), (w * 0.75, length * 0.3, top)]
    S.hull([Vector((x + px, ankle.y + py, pz)) for px, py, pz in pts], mat, weights)
