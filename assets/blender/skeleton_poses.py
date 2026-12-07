"""Six showy mid-air poses for the skeleton's double jump. Each clip is 16 frames at 24 fps, starts and ends close to
the rest pose so it blends in and out of the Jump clip, and is played once by the game on a lucky double jump."""
import math

from lib import animate, raised

TAU = math.tau
FRAMES = 16
POSES = ["SK_Pose1", "SK_Pose2", "SK_Pose3", "SK_Pose4", "SK_Pose5", "SK_Pose6"]


def r(x=0.0, y=0.0, z=0.0):
    return {'r': (x, y, z)}


def crouch():
    return {"spine": r(0.12), "thigh.L": r(-0.35), "thigh.R": r(-0.35), "shin.L": r(0.6), "shin.R": r(0.6),
            "upperarm.L": r(-0.3, 0, -0.2), "upperarm.R": r(-0.3, 0, 0.2)}


def tuck(spin, arms=-0.7):
    return {"hips": r(spin), "spine": r(0.55), "chest": r(0.3), "head": r(0.35),
            "upperarm.L": r(arms, 0, 0.1), "upperarm.R": r(arms, 0, -0.1), "forearm.L": r(-1.4), "forearm.R": r(-1.4),
            "thigh.L": r(-1.7), "thigh.R": r(-1.7), "shin.L": r(2.1), "shin.R": r(2.1)}


def flip(direction):
    """Forward (+1) or backward (-1) somersault: wind up, tuck, spin one full turn, open out."""
    spin = TAU * direction
    return {0: crouch(), 3: {**tuck(0.0), "hips": r(-0.2 * direction)}, 5: tuck(spin * 0.2), 8: tuck(spin * 0.55),
            11: tuck(spin * 0.88), 13: {**tuck(spin), "spine": r(0.1), "thigh.L": r(-0.6), "thigh.R": r(-0.6),
                                         "shin.L": r(0.8), "shin.R": r(0.8)}, 16: {"hips": r(spin)}}


def pose_tumble():
    keys = flip(1)
    keys[0] = {**crouch(), "upperarm.L": raised(-2.6, -0.5), "upperarm.R": raised(-2.6, 0.5)}
    return keys


def pose_backflip():
    keys = flip(-1)
    keys[0] = {**crouch(), "upperarm.L": raised(-2.8, -0.5), "upperarm.R": raised(-2.8, 0.5)}
    keys[3] = {**keys[3], "spine": r(-0.35), "head": r(-0.3)}
    return keys


def pose_lounge():
    """Lying on one side, propped on an elbow with the head in the hand, legs crossed."""
    lie = {"hips": r(0, 0, 1.3), "spine": r(0.0, 0.0, -0.1), "head": r(-0.15, 0, -0.5),
           "upperarm.R": r(-1.2, 0, 0.4), "forearm.R": r(-2.2), "hand.R": r(0, 0, 0.2),
           "upperarm.L": r(-0.2, 0, -0.1), "forearm.L": r(-0.3),
           "thigh.L": r(-0.95), "shin.L": r(1.3), "thigh.R": r(-0.45, 0, 0.1), "shin.R": r(0.8), "jaw": r(0.15)}
    settle = {k: dict(v) for k, v in lie.items()}
    settle["hips"] = r(0, 0, 1.18)
    return {0: crouch(), 4: {**lie, "hips": r(0, 0, 0.7)}, 7: lie, 11: settle, 13: lie, 16: {**crouch(), "hips": r(0, 0, 0.3)}}


def pose_victory():
    """Both arms up in a V, chest out, jaw open in a cheer."""
    v = {"spine": r(-0.12), "chest": r(-0.12), "head": r(-0.3), "jaw": r(0.45),
         "upperarm.L": r(-2.9, 0, 0.55), "upperarm.R": r(-2.9, 0, -0.55), "forearm.L": r(-0.15), "forearm.R": r(-0.15),
         "thigh.L": r(-0.1, 0, -0.18), "thigh.R": r(-0.1, 0, 0.18), "shin.L": r(0.2), "shin.R": r(0.2)}
    cheer = {**v, "hips": {'r': (0, 0.0, 0), 'l': (0, 0.06, 0)}, "upperarm.L": r(-3.0, 0, 0.7), "upperarm.R": r(-3.0, 0, -0.7)}
    return {0: crouch(), 4: v, 8: cheer, 12: v, 16: {**crouch(), "jaw": r(0.2)}}


def pose_pirouette():
    """Two fast turns on one leg, arms out, the other foot tucked against the knee."""
    def turn(a):
        return {"hips": r(0, a, 0), "head": r(-0.15), "spine": r(-0.05), "upperarm.L": r(-0.1, 0, -1.45),
                "upperarm.R": r(-0.1, 0, 1.45), "forearm.L": r(-0.25), "forearm.R": r(-0.25),
                "thigh.R": r(-1.0, 0, 0.45), "shin.R": r(1.9), "thigh.L": r(-0.05), "jaw": r(0.15)}
    return {0: crouch(), 3: turn(0.0), 8: turn(TAU), 13: turn(TAU * 2 - 0.5), 16: {**crouch(), "hips": r(0, TAU * 2, 0)}}


def pose_superman():
    """Flying like a hero: body flat, one fist stretched forward, the other arm back, legs trailing."""
    fly = {"hips": r(1.3), "spine": r(0.1), "chest": r(0.05), "head": r(-0.9),
           "upperarm.R": r(-2.95, 0, 0.1), "forearm.R": r(-0.1), "upperarm.L": r(0.4, 0, -0.15), "forearm.L": r(-0.2),
           "thigh.L": r(0.45, 0, -0.12), "thigh.R": r(0.45, 0, 0.12), "shin.L": r(0.25), "shin.R": r(0.1),
           "foot.L": r(-0.2), "foot.R": r(-0.2), "jaw": r(0.2)}
    return {0: crouch(), 3: {**fly, "hips": r(0.7)}, 6: fly, 11: {**fly, "hips": r(1.38)}, 16: {**crouch(), "hips": r(0.3)}}


BUILDERS = [pose_tumble, pose_backflip, pose_lounge, pose_victory, pose_pirouette, pose_superman]


def build(arm):
    """Creates the SK_Pose1..6 actions and one NLA track each, next to the existing Idle/Run/Jump/Throw/Hit tracks."""
    ad = arm.animation_data
    for name, make in zip(POSES, BUILDERS):
        act = animate(arm, name, make(), loop=False)
        track = ad.nla_tracks.get(name[3:]) or ad.nla_tracks.new()
        track.name = name[3:]
        for strip in list(track.strips):
            track.strips.remove(strip)
        track.strips.new(track.name, int(act.frame_range[0]), act)
    ad.action = None
    return POSES
