"""Hand-held weapons. Each factory returns weapon(centre, axis, bone) for sculpt_body.armed_arm.

'grip' is the handle radius; heights are measured along the handle from the middle of the fist."""
from mathutils import Matrix, Vector


def placement(centre, axis, side=-1, roll=0.55):
    """Local x is the cutting edge (it leads the downward swing, rolled outward), z runs along the handle."""
    lead = Vector((side * roll, 0, -1))
    edge = (lead - axis * lead.dot(axis)).normalized()
    turn = Matrix((edge, axis.cross(edge), axis)).transposed().to_4x4()
    return Matrix.Translation(centre) @ turn


def shaft(S, place, rings, mat, bone, sides=6, jitter=0.0):
    S.loft([(place @ Vector((0, 0, h)), r, r) for h, r in rings], sides, mat, bone, jitter=jitter, seed=5)


def cleaver(S, wood, gold, steel, bright, grip):
    def weapon(centre, axis, bone):
        place = placement(centre, axis)
        shaft(S, place, ((-0.13, grip * 1.2), (-0.1, grip), (0.1, grip), (0.16, grip * 1.1)), wood, bone)
        shaft(S, place, ((-0.165, grip * 0.7), (-0.14, grip * 1.5), (-0.12, grip * 1.1)), gold, bone)
        S.slab([(-0.045, 0.15), (0.06, 0.15), (0.17, 0.27), (0.16, 0.43), (-0.045, 0.39)], 0.036, steel, bone, place)
        S.slab([(0.06, 0.15), (0.095, 0.165), (0.205, 0.27), (0.19, 0.455), (0.16, 0.43), (0.17, 0.27)], 0.016, bright, bone, place)
    return weapon


def spear(S, wood, cord, steel, grip):
    def weapon(centre, axis, bone):
        place = placement(centre, axis, roll=1.2)
        shaft(S, place, ((-0.34, grip * 0.8), (0.0, grip), (0.5, grip * 0.85)), wood, bone)
        shaft(S, place, ((0.42, grip * 1.1), (0.46, grip * 1.7), (0.52, grip * 1.1)), cord, bone)
        S.loft([(place @ Vector((0, 0, h)), w, d) for h, w, d in
                ((0.5, 0.035, 0.02), (0.58, 0.085, 0.028), (0.78, 0.004, 0.004))], 4, steel, bone)
    return weapon


def club(S, wood, band, spike, grip, length=0.9):
    def weapon(centre, axis, bone):
        place = placement(centre, axis)
        shaft(S, place, ((-0.16, grip * 1.3), (-0.1, grip), (0.18, grip * 1.1), (length * 0.55, grip * 2.2),
                         (length * 0.82, grip * 3.0), (length, grip * 2.1)), wood, bone, sides=7, jitter=0.1)
        shaft(S, place, ((length * 0.6, grip * 2.55), (length * 0.66, grip * 2.75)), band, bone, sides=7)
        for k, h in enumerate((0.74, 0.86, 0.78, 0.92, 0.72)):
            turn = place @ Matrix.Rotation(k * 1.26, 4, "Z")
            S.cone(turn @ Vector((grip * 2.3, 0, length * h)), turn @ Vector((grip * 4.4, 0, length * h + 0.02)),
                   grip * 0.8, spike, bone)
    return weapon


def axe(S, wood, band, steel, bright, grip):
    def weapon(centre, axis, bone):
        place = placement(centre, axis, roll=0.8)
        shaft(S, place, ((-0.2, grip * 1.25), (-0.15, grip), (0.62, grip)), wood, bone)
        shaft(S, place, ((0.38, grip * 1.7), (0.56, grip * 1.7)), band, bone)
        for s in (1, -1):
            body = [(0.0, 0.40), (0.13, 0.33), (0.20, 0.30), (0.22, 0.48), (0.19, 0.66), (0.12, 0.62), (0.0, 0.54)]
            S.slab([(s * x, z) for x, z in body], 0.04, steel, bone, place)
            edge = [(0.19, 0.30), (0.25, 0.28), (0.285, 0.48), (0.24, 0.69), (0.18, 0.66), (0.215, 0.48)]
            S.slab([(s * x, z) for x, z in edge], 0.016, bright, bone, place)
        S.cone(place @ Vector((0, 0, 0.6)), place @ Vector((0, 0, 0.74)), grip * 1.2, steel, bone)
    return weapon


def sword(S, hilt, trim, steel, bright, grip):
    def weapon(centre, axis, bone):
        place = placement(centre, axis, roll=0.9)
        shaft(S, place, ((-0.1, grip), (0.1, grip)), hilt, bone)
        shaft(S, place, ((-0.16, grip * 0.7), (-0.125, grip * 1.7), (-0.09, grip * 1.0)), trim, bone)
        S.slab([(-0.15, 0.11), (-0.17, 0.17), (-0.05, 0.15), (0.05, 0.15), (0.17, 0.17), (0.15, 0.11), (0.0, 0.085)],
               0.06, trim, bone, place)
        S.loft([(place @ Vector((0, 0, h)), w, d) for h, w, d in
                ((0.14, 0.062, 0.02), (0.68, 0.052, 0.018), (0.84, 0.004, 0.004))], 4, steel, bone)
        S.slab([(-0.008, 0.16), (0.008, 0.16), (0.006, 0.68), (-0.006, 0.68)], 0.05, bright, bone, place)
    return weapon
