"""Food, plants, charms and other collectibles."""
import ui_kit as k
from icons_hero import skull_head
from icons_weapons import fuse


def meat():
    k.tube((17, 18, 0), (26, 27, 0), 2.6, "cream")
    for x, y in ((28.5, 26), (25.5, 29.5)):
        k.ball(x, y, 3.2, "cream")
    k.ball(13, 13, 11.5, "wood", squash=(1.05, 1.0, 0.85), detail=2)
    k.ball(10, 9.5, 4, "orange", d=8.2, squash=(1.2, 0.8, 0.4), rot=-35)


def milk():
    k.lathe(16, [(8, 30), (8.6, 28), (8.6, 14), (4.8, 9), (4.8, 6)], "white", 8)
    k.lathe(16, [(8.9, 16), (8.9, 24)], "aqua", 8)
    k.lathe(16, [(5.6, 2), (5.6, 6.5)], "coral", 8)
    k.slab([(16, 17), (19, 21), (16, 23.5), (13, 21)], "white", 1.5, 0.3, d=9)


def potion():
    k.lathe(16, [(7, 31), (11.5, 27), (11.5, 22), (9, 16), (4, 13)], "violet", 8)
    k.lathe(16, [(4, 13), (4, 7)], "sky", 8)
    k.lathe(16, [(5.4, 5), (5.4, 8)], "pale", 8)
    k.lathe(16, [(3.8, 1), (4.4, 5)], "wood", 8)
    for x, y, r in ((12, 23, 2.4), (19, 26, 1.6), (18.5, 19, 1.3)):
        k.ball(x, y, r, "butter", d=11.2)


def fang():
    k.slab([(4, 3), (28, 3), (28, 9), (4, 9)], "wine", 9, 1.8)
    for x, side in ((10, 1), (22, -1)):
        k.slab([(x - 5.5, 8), (x + 5.5, 8), (x + 3.5 + side, 18), (x + side * 2.5, 30), (x - 3.5 + side, 18)],
               "cream", 6, 1.2, apex=(x, 14, 3))


def vampfang():
    fang()
    start = set(k.collection().objects)
    k.slab([(16, 2), (23, 12), (26, 19), (23.5, 26), (16, 30), (8.5, 26), (6, 19), (9, 12)], "red", 6, 1.4,
           apex=(16, 20, 5))
    k.place(set(k.collection().objects) - start, 16, 24, 0.5, d=7)


def shroom():
    k.lathe(16, [(6.5, 30), (5, 24), (5.5, 16)], "cream", 8)
    k.lathe(16, [(13.5, 18), (14.5, 15), (11, 7), (5, 3), (0.8, 2)], "red", 10)
    for x, y, r, d in ((10.5, 10, 2.8, 10), (20.5, 8, 2.2, 9.5), (17, 14.5, 2.0, 13), (25, 14, 1.7, 7)):
        k.ball(x, y, r, "cream", d=d, squash=(1, 1, 0.6))


def scroll():
    k.slab([(7, 6), (25, 6), (25, 26), (7, 26)], "cream", 3, 0.6)
    for y in (5, 27):
        k.tube((4, y, 1), (28, y, 1), 3.4, "bone", sides=8)
        for x in (3, 29):
            k.ball(x, y, 2.6, "wood", d=1)
    for y, end in ((11.5, 22), (15.5, 20), (19.5, 18)):
        k.slab(k.bar(10, y, end, y, 1.8), "violet", 1, 0.2, d=2)
    k.slab(k.ngon(22.5, 21.5, 3.4, 8), "red", 2, 0.6, d=2.8)


def feather():
    outline = [(4, 29), (6, 18), (12, 9), (21, 3), (30, 1), (29, 9), (24, 12), (27, 14), (22, 21), (17, 22),
               (18, 25), (11, 26)]
    k.slab(outline, "sky", 2.5, 0.9)
    k.tube((2, 31, 2), (26, 5, 2), 1.1, "white", r2=0.4, sides=5)
    for x, y in ((11, 20), (16, 14.5)):
        k.slab(k.bar(x, y, x + 6, y + 1.5, 1.2), "aqua", 1, 0.2, d=1.4)


def cactus():
    k.lathe(16, [(4.2, 23), (4.6, 8), (3.2, 4), (1, 3)], "green", 8)
    k.sweep([(14, 18, 2.8), (7.5, 18, 2.8), (7, 11, 2.6), (7, 9.5, 1.4)], "green", 6)
    k.sweep([(18, 15, 2.8), (24.5, 15, 2.8), (25, 8, 2.6), (25, 6.5, 1.4)], "green", 6)
    for x, y, dx, dy in ((12, 9, -3, -1), (20, 20, 3, 0), (7, 12, -3.5, -1), (25, 10, 3.5, -1), (16, 3, 0, -3)):
        k.tube((x, y, 3), (x + dx, y + dy, 4), 0.9, "cream", r2=0.1, sides=4)
    k.lathe(16, [(7, 31), (9, 24), (9.8, 24)], "orange", 8)
    k.lathe(16, [(10.2, 22), (10.2, 25)], "coral", 8)


def clover():
    for angle in (-90, 0, 90, 180):
        start = set(k.collection().objects)
        k.slab([(16, 15), (9.5, 10), (9, 5), (12.5, 2), (16, 5), (19.5, 2), (23, 5), (22.5, 10)], "green", 4, 1.4)
        k.turn(set(k.collection().objects) - start, roll=angle + 45)
    k.sweep([(16, 17, 1.4), (18, 24, 1.3), (23, 30, 1.1)], "leaf", 5, d=-1)
    k.ball(16, 16, 2.8, "butter", d=3)


def swirl():
    path = []
    for i in range(33):
        t = i / 32
        x, y = k.ngon(16, 16, 2 + 12.5 * t, 1, t * 620)[0]
        path.append((x, y, 1.2 + 1.9 * t))
    k.sweep(path, "violet", 6)
    k.ball(16, 16, 3.6, "sky", d=2)
    for x, y, r in ((28, 27, 2.6), (5, 5, 2.2), (4, 27, 1.8)):
        k.slab(k.star(x, y, r * 1.6, r * 0.6, 4), "butter", 2, 0.3, d=2)


def frost():
    for angle in (0, 60, 120):
        start = set(k.collection().objects)
        k.slab([(14.5, 3), (16, 1), (17.5, 3), (17.5, 29), (16, 31), (14.5, 29)], "sky", 3.5, 0.8)
        for y, side in ((7, -1), (25, 1)):
            for x in (-1, 1):
                k.slab(k.bar(16, y - side * 2, 16 + x * 5, y + side * 2.5, 2.2), "white", 3, 0.6)
        k.turn(set(k.collection().objects) - start, roll=angle)
    k.slab(k.ngon(16, 16, 5, 6), "aqua", 4, 0.8, d=1.5, apex=(16, 16, 3))


def skullbomb():
    k.ball(16, 19, 12.5, "indigo", detail=2)
    skull_head(16, 19, 0.62, d=7.5)
    k.tube((19, 9, 1), (21, 6.5, 1), 3.6, "iron")
    fuse(21, 6.5, 1)


ICONS = {f.__name__: f for f in (meat, milk, potion, fang, vampfang, shroom, scroll, feather, cactus, clover, swirl, frost,
                                 skullbomb)}
