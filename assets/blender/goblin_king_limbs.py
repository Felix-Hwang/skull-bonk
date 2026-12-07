"""The king's arms with gold pauldrons, the spiked club in his right fist, and fur-cuffed legs."""
import sculpt_body
from sculpt import blend
from sculpt_parts import pauldron
from sculpt_weapons import club

CLUB_AXIS = (-0.22, -0.85, 0.48)


def arms(S, M, J):
    radii, mats = (0.135, 0.105, 0.088), (M['skin'], M['skin'], M['gold'], M['skin2'])
    sculpt_body.arm(S, *sculpt_body.arm_points(J, 1), 1, radii, mats, 0.22, cuff=1.0, hand_bone="hand.L")
    sculpt_body.armed_arm(S, *sculpt_body.arm_points(J, -1), -1, radii, mats, 0.23, CLUB_AXIS,
                          club(S, M['wood'], M['metal'], M['metal'], 0.045, 0.9), hold_bone="hand.R")
    for s, n in ((1, "L"), (-1, "R")):
        weights = blend("spine", f"upperarm.{n}", 0.2)
        pauldron(S, (s * 0.45, -0.02, 0.95), s, 0.16, M['gold'], M['cape'], weights)
        S.cone((s * 0.51, -0.02, 1.03), (s * 0.66, -0.02, 1.17), 0.055, M['gold'], weights)


def legs(S, M, J):
    for s, n in sculpt_body.SIDE.items():
        ankle = J[f"shin.{n}"][1]
        sculpt_body.leg(S, J[f"thigh.{n}"][0], J[f"shin.{n}"][0], ankle, s, (0.15, 0.115, 0.092),
                        (M['belt'], M['skin'], M['skin2']))
        sculpt_body.boot(S, ankle.x, ankle, 0.25, 0.3, M['skin2'], f"foot.{n}")
        cuff = [((ankle.x, 0.01, z), r, r) for z, r in ((0.12, 0.1), (0.16, 0.14), (0.22, 0.115))]
        S.loft(cuff, 9, M['fur'], f"shin.{n}", jitter=0.14, seed=23 + s, twist=True)
        for dx in (-0.065, 0.0, 0.065):
            S.cone((ankle.x + dx, -0.18, 0.045), (ankle.x + dx * 1.2, -0.265, 0.018), 0.032, M['tooth'], f"foot.{n}")


def build(S, M, spec):
    J = sculpt_body.joints(spec)
    arms(S, M, J)
    legs(S, M, J)
