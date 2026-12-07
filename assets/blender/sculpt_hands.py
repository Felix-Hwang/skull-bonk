"""A hand closed around a handle, anatomically left or right.

The wrist sits behind the handle, the back of the hand faces away from the body, the fingers cross the knuckle
side toward the body and the thumb closes over them from the wrist side, on the business end of the handle."""
from mathutils import Vector

HAND = 0.17  # width of a hand built at size 1


def grip_frame(centre, axis, wrist, side):
    """Unit vectors (axis, knuckles, outward) for the hand on side +1 (left) or -1 (right)."""
    axis = Vector(axis).normalized()
    to_wrist = Vector(wrist) - Vector(centre)
    knuckles = -(to_wrist - axis * to_wrist.dot(axis)).normalized()
    outward = axis.cross(knuckles).normalized()
    if outward.x * side < 0:
        outward = -outward
    return axis, knuckles, outward


def grip(S, centre, axis, wrist, side, size, skin, weights, shade=None):
    centre, wrist = Vector(centre), Vector(wrist)
    axis, knuckles, outward = grip_frame(centre, axis, wrist, side)
    k = size / HAND

    def at(out, ahead, up):
        return centre + (outward * out + knuckles * ahead + axis * up) * k

    palm = [wrist + (outward * o + axis * u) * k for o in (-0.036, 0.042) for u in (-0.048, 0.048)]
    palm += [at(o, a, u) for o, a, u in (
        (0.086, -0.030, -0.064), (0.086, -0.030, 0.062), (0.088, 0.030, -0.064), (0.088, 0.030, 0.062),
        (0.036, 0.046, -0.064), (0.036, 0.046, 0.062), (0.028, -0.046, -0.056), (0.028, -0.046, 0.056))]
    S.hull(palm, skin, weights)
    finger = 0.030 * k
    for n, up in enumerate((-0.047, 0.001, 0.049)):
        path = [((0.052, 0.036), 1.0), ((0.006, 0.054), 1.0), ((-0.044, 0.030), 0.9), ((-0.048, -0.012), 0.6)]
        S.loft([(at(o, a, up), finger * r, finger * r) for (o, a), r in path], 5,
               shade if (shade and n == 1) else skin, weights)
    thumb = [((0.012, -0.056, 0.040), 1.25), ((-0.040, -0.036, 0.074), 1.05), ((-0.048, 0.022, 0.082), 0.6)]
    S.loft([(at(*p), finger * r, finger * r) for p, r in thumb], 5, skin, weights)


def open_hand(S, wrist, along, side, size, mat, weights, nail=None):
    """A slack clawing hand: palm toward the body, fingers curling inward, thumb in front."""
    w, d = Vector(wrist), Vector(along).normalized()
    front = Vector((0, -1, 0))
    across = (front - d * front.dot(d)).normalized()
    out = d.cross(across).normalized()
    if out.x * side < 0:
        out = -out

    def at(a, b, c):
        return w + (d * a + across * b + out * c) * size

    S.hull([at(a, b, c) for a, b, c in (
        (-0.05, -0.3, -0.16), (-0.05, 0.3, -0.16), (-0.05, -0.3, 0.18), (-0.05, 0.3, 0.18),
        (0.55, -0.44, -0.1), (0.55, 0.44, -0.1), (0.52, -0.42, 0.14), (0.52, 0.42, 0.14))], mat, weights)
    r = size * 0.15
    for b in (-0.3, 0.0, 0.3):
        S.loft([(at(0.45, b, 0.02), r, r), (at(0.85, b * 1.15, -0.06), r * 0.85, r * 0.85),
                (at(1.04, b * 1.2, -0.28), r * 0.4, r * 0.4)], 5, mat, weights)
        if nail:
            S.cone(at(1.02, b * 1.2, -0.26), at(1.14, b * 1.2, -0.46), r * 0.35, nail, weights)
    S.loft([(at(0.15, 0.3, -0.04), r, r), (at(0.45, 0.55, -0.18), r * 0.8, r * 0.8),
            (at(0.66, 0.55, -0.34), r * 0.4, r * 0.4)], 5, mat, weights)
