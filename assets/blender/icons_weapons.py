"""Weapons: each reads as the thing that appears in the fight."""
import ui_kit as k


def blade(tip_y, base_y, half, color="steel"):
    k.slab([(16, tip_y), (16 + half, tip_y + half * 1.3), (16 + half, base_y), (16 - half, base_y),
            (16 - half, tip_y + half * 1.3)], color, 3, 1.4, apex=(16, (tip_y + base_y) / 2, 2.2))


def sword():
    start = set(k.collection().objects)
    blade(0, 22, 4.2)
    k.slab([(7, 21), (25, 21), (23.5, 25), (8.5, 25)], "gold", 6, 1.0)
    k.tube((16, 25, 0), (16, 30, 0), 2.1, "wine")
    k.ball(16, 31.5, 2.8, "gold")
    k.turn(set(k.collection().objects) - start, roll=40)


def dagger():
    start = set(k.collection().objects)
    blade(3, 19, 4.8)
    k.slab([(6, 17), (10, 19), (22, 19), (26, 17), (24, 23), (8, 23)], "violet", 6, 1.0)
    k.tube((16, 22, 0), (16, 29, 0), 2.4, "wine")
    k.ball(16, 30, 3, "violet")
    k.slab(k.ngon(16, 21, 2, 4), "coral", 2, 0.4, d=3.5)
    k.turn(set(k.collection().objects) - start, roll=-35)


def lance():
    """The ghost spear: spectral blues instead of wood and steel."""
    k.tube((3, 29, 0), (22, 10, 0), 1.9, "violet")
    for t in (0.2, 0.34):
        x, y = 3 + 19 * t, 29 - 19 * t
        k.tube((x - 1, y + 1, 0), (x + 1, y - 1, 0), 3.0, "pale")
    k.slab([(31, 1), (28.5, 13), (22, 13), (19, 10), (19, 3.5)], "sky", 3, 1.2, apex=(24, 8, 3))
    for x, y, r in ((13, 8, 2.6), (24, 19, 2.2), (8, 15, 1.6)):
        k.slab(k.ngon(x, y, r, 4, ry=r * 1.6), "aqua", 2, 0.4, apex=(x, y, 2))


def spikes():
    k.slab([(2, 25), (9, 22.5), (23, 22.5), (30, 25), (26, 31), (6, 31)], "bark", 14, 1.8)
    for base, tip, width, d in (((9, 25), (4, 8), 4, 1), ((23, 25), (28, 9), 4, 1), ((16, 26), (16, 1), 5, 4)):
        k.tube((base[0], base[1], d), (tip[0], tip[1], d), width, "cream", r2=0.2, sides=5)
    for x, y in ((6, 24), (27, 23), (21, 29)):
        k.ball(x, y, 2.2, "wood", d=8)


def aura():
    k.sweep(k.arc_path(16, 16, 12.5, 0, 360, 2.4, 16), "violet", 6)
    k.sweep(k.arc_path(16, 16, 8, 0, 360, 1.2, 12), "sky", 5)
    k.slab(k.star(16, 16, 8, 2.8, 4), "butter", 4, 0.5, apex=(16, 16, 4))
    for angle in (45, 135, 225, 315):
        x, y = k.ngon(16, 16, 12.5, 1, angle)[0]
        k.ball(x, y, 2.6, "sky", d=2)


def fuse(x, y, d):
    k.sweep([(x, y, 1.1), (x + 2, y - 3, 1.0), (x + 5, y - 3.5, 0.9)], "bone", 5, d=d)
    k.slab(k.star(x + 6.5, y - 3.5, 5, 2, 6), "gold", 2, 0.3, d=d + 1, apex=(x + 6.5, y - 3.5, 2))
    k.slab(k.ngon(x + 6.5, y - 3.5, 2, 6), "coral", 2, 0.3, d=d + 3)


def bomb():
    k.ball(14, 19, 11.5, "indigo", detail=2)
    k.tube((18.5, 11, 2), (21, 8, 2), 4, "iron")
    k.ball(9.5, 14.5, 2.4, "lilac", d=9.5, squash=(1, 1.2, 0.6))
    fuse(21, 8, 2)


def boomerang():
    """A bone bent into a boomerang, knobs on both ends."""
    k.sweep([(6, 9, 3.2), (14, 7, 3.4), (21, 10, 3.8), (24.5, 17, 3.4), (24, 26, 3.2)], "cream", 6, twist=30)
    for x, y in ((4.5, 6.5), (4.5, 12.5), (21, 28), (27, 28)):
        k.ball(x, y, 3.4, "cream")
    for x, y, r in ((6, 22, 12), (9, 28, 9)):
        k.sweep(k.arc_path(x + 8, y - 6, r, 105, 165, 0.9, 5), "sky", 4)


def lightning():
    k.slab([(18, 1), (6, 18), (14, 18), (10, 31), (27, 12), (18, 12), (24, 1)], "gold", 6, 1.5)


def shockwave():
    k.sweep(k.arc_path(16, 17, 13.5, 0, 360, 1.7, 16), "orange", 5, d=-2)
    k.sweep(k.arc_path(16, 17, 8.5, 0, 360, 1.9, 12), "coral", 5)
    k.slab(k.star(16, 17, 7.5, 4, 7), "butter", 4, 0.6, d=1, apex=(16, 17, 4))


ICONS = {f.__name__: f for f in (sword, dagger, lance, spikes, aura, bomb, boomerang, lightning, shockwave)}
