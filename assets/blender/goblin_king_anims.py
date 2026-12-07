from lib import animate, mirror, raised

K = 2.4
CLIPS = ["GK_Idle", "GK_Walk", "GK_Attack", "GK_Roar", "GK_Hit", "GK_Death"]


# Club arm in the poses that lift it: (upper arm swing, upper arm out, elbow, wrist), chosen to clear the head.
CLUB = {"wind": (-2.3, 1.0, 0.0, 0.0), "roar": (-0.6, 0.9, 0.0, 0.0), "wobble": (-0.5, 0.9, -0.2, 0.0),
        "down": (-2.4, 0.8, 0.0, 0.0)}


def r(x, y=0.0, z=0.0):
    return {'r': (x, y, z)}


def club_arm(pose):
    flex, out, elbow, wrist = CLUB[pose]
    return {"upperarm.R": raised(flex, out), "forearm.R": r(elbow), "hand.R": r(wrist)}


def idle(arm):
    a = {"hips": {'l': (0, 0, 0)}, "spine": r(0.08), "head": r(-0.05, 0, 0.05), "jaw": r(0.05), "cape": r(0.05),
         "upperarm.L": r(0, 0, -0.15), "upperarm.R": r(-0.2, 0, 0.12), "forearm.L": r(-0.3), "forearm.R": r(-0.3),
         "ear.L": r(0), "ear.R": r(0)}
    b = {"hips": {'l': (0, -0.04 * K, 0)}, "spine": r(0.13), "head": r(-0.12, 0, -0.05), "jaw": r(0.2), "cape": r(0.1),
         "upperarm.L": r(0.05, 0, -0.2), "upperarm.R": r(-0.15, 0, 0.18), "forearm.L": r(-0.4), "forearm.R": r(-0.4),
         "ear.L": r(-0.15), "ear.R": r(-0.15), "thigh.L": r(-0.12), "thigh.R": r(-0.12),
         "shin.L": r(0.24), "shin.R": r(0.24), "foot.L": r(-0.12), "foot.R": r(-0.12)}
    animate(arm, "GK_Idle", {0: a, 20: b, 40: a})


def walk(arm):
    stomp = {"hips": {'l': (0, -0.05 * K, 0)}, "spine": r(0.15, 0.12, 0.06), "head": r(-0.12, -0.1), "jaw": r(0.1), "cape": r(0.15),
             "thigh.L": r(-0.6), "shin.L": r(0.3), "foot.L": r(-0.2), "thigh.R": r(0.35), "shin.R": r(0.5), "foot.R": r(0.2),
             "upperarm.L": r(0.45, 0, -0.2), "forearm.L": r(-0.4), "upperarm.R": r(-0.45, 0, 0.15), "forearm.R": r(-0.4),
             "ear.L": r(-0.25), "ear.R": r(0.1)}
    lift = {"hips": {'l': (0, 0.04 * K, 0)}, "spine": r(0.12, 0, -0.03), "head": r(-0.1), "jaw": r(0.25), "cape": r(0.35),
            "thigh.L": r(-0.05), "shin.L": r(0.2), "foot.L": r(0), "thigh.R": r(-0.5), "shin.R": r(1.0), "foot.R": r(0.2),
            "upperarm.L": r(0, 0, -0.2), "forearm.L": r(-0.4), "upperarm.R": r(-0.2, 0, 0.15), "forearm.R": r(-0.4),
            "ear.L": r(0.2), "ear.R": r(0.2)}
    stomp2, lift2 = mirror(stomp), mirror(lift)
    stomp2["upperarm.R"], stomp2["forearm.R"] = r(0.1, 0, 0.15), r(-0.6)   # club arm swings less
    animate(arm, "GK_Walk", {0: stomp, 4: lift, 8: stomp2, 12: lift2, 16: stomp})


def attack(arm):
    wind = {"spine": r(-0.35, -0.15), "head": r(0.15, 0.1), "jaw": r(0.45), "hips": {'l': (0, 0.05 * K, 0)}, "cape": r(-0.1),
            **club_arm("wind"),
            "upperarm.L": raised(-2.3, -0.5), "forearm.L": r(-0.4), "ear.L": r(0.35), "ear.R": r(0.35),
            "thigh.L": r(-0.3), "shin.L": r(0.3)}
    slam = {"spine": r(0.6, 0.1), "head": r(-0.3), "jaw": r(0.15), "hips": {'l': (0, -0.1 * K, 0)}, "cape": r(-0.1),
            "upperarm.R": r(-0.75, 0, 0.1), "forearm.R": r(-0.1), "hand.R": r(0.6),
            "upperarm.L": r(-0.7, 0, -0.2), "forearm.L": r(-0.2), "ear.L": r(-0.5), "ear.R": r(-0.5),
            "thigh.L": r(-0.7), "shin.L": r(0.7), "thigh.R": r(0.25), "shin.R": r(0.55)}
    animate(arm, "GK_Attack", {0: {}, 10: wind, 14: slam, 20: slam, 28: {}}, loop=False)


def roar(arm):
    crouch = {"spine": r(0.4), "head": r(0.1), "hips": {'l': (0, -0.06 * K, 0)},
              "upperarm.L": r(0.2, 0, -0.3), "upperarm.R": r(0.2, 0, 0.3), "forearm.L": r(-0.6), "forearm.R": r(-0.6),
              "thigh.L": r(-0.3), "thigh.R": r(-0.3), "shin.L": r(0.6), "shin.R": r(0.6), "foot.L": r(-0.3), "foot.R": r(-0.3)}
    up = {"spine": r(-0.35), "head": r(-0.45), "jaw": r(0.7), "hips": {'l': (0, 0.02 * K, 0)}, "cape": r(0.4),
          "upperarm.L": r(-0.4, 0, -1.2), "forearm.L": r(-1.2), **club_arm("roar"),
          "ear.L": r(0.5), "ear.R": r(0.5)}
    shake = dict(up, head=r(-0.4, 0.12), jaw=r(0.6), cape=r(0.55))
    animate(arm, "GK_Roar", {0: {}, 6: crouch, 12: up, 18: shake, 24: up, 30: shake, 40: {}}, loop=False)


def hit(arm):
    h = {"spine": r(-0.3, 0, 0.12), "head": r(-0.35, 0, 0.2), "jaw": r(0.4), "hips": {'l': (0, 0, 0.06 * K)}, "cape": r(-0.2),
         "ear.L": r(0.5), "ear.R": r(0.5), "upperarm.L": r(-0.3, 0, -0.5), "upperarm.R": r(-0.4, 0, 0.4)}
    animate(arm, "GK_Hit", {0: {}, 2: h, 10: {}}, loop=False)


def death(arm):
    wobble = {"root": r(-0.1), "spine": r(-0.3), "head": r(-0.5), "jaw": r(0.6),
              "upperarm.L": r(-0.5, 0, -0.8), **club_arm("wobble"), "ear.L": r(0.4), "ear.R": r(0.4)}
    down = {"root": {'r': (1.45, 0, 0), 'l': (0, 0, 0.45 * K)}, "spine": r(0.1), "head": r(-0.6, 0, 0.3), "jaw": r(0.5),
            "cape": r(-0.4), "upperarm.L": raised(-2.4, -0.6), **club_arm("down"),
            "ear.L": r(-0.6), "ear.R": r(-0.6), "thigh.L": r(0.3), "thigh.R": r(0.2)}
    bounce = dict(down, root={'r': (1.35, 0, 0), 'l': (0, 0, 0.5 * K)})
    animate(arm, "GK_Death", {0: {}, 8: wobble, 18: down, 22: bounce, 30: down}, loop=False)


def build(arm):
    for fn in (idle, walk, attack, roar, hit, death):
        fn(arm)
    return CLIPS
