"""Items that are worn or used as tools."""
import ui_kit as k
from icons_hero import skull_head


def hammer():
    start = set(k.collection().objects)
    k.tube((16, 12, 0), (16, 30, 0), 2.4, "wood")
    k.tube((16, 24, 0), (16, 30, 0), 3.0, "bark")
    k.slab([(5, 3), (27, 3), (27, 14), (5, 14)], "steel", 11, 2.0)
    for x in (5, 24):
        k.slab([(x - 0.8, 2.2), (x + 3.8, 2.2), (x + 3.8, 14.8), (x - 0.8, 14.8)], "iron", 12.5, 1.0)
    k.turn(set(k.collection().objects) - start, roll=-30)


def hourglass():
    for y in (2, 26):
        k.lathe(16, [(11, y), (11, y + 4)], "wood", 8)
    k.lathe(16, [(8.5, 6), (7.5, 10), (2, 16)], "sky", 8)
    k.lathe(16, [(2, 16), (7.5, 22), (8.5, 26)], "sky", 8)
    k.slab([(11, 10), (21, 10), (16, 15.5)], "gold", 2, 0.4, d=7)
    k.slab([(16, 18), (22.5, 25.5), (9.5, 25.5)], "gold", 2, 0.4, d=7.5)
    for x in (6.5, 25.5):
        k.tube((x, 6, 0), (x, 26, 0), 1.2, "amber")


def boots():
    k.slab([(7, 3), (19, 3), (19, 17), (28, 19), (30, 22), (30, 26), (7, 26)], "wood", 11, 2.2)
    k.slab([(5.5, 3), (20.5, 3), (20.5, 8), (5.5, 8)], "gold", 13, 1.0)
    k.slab([(6, 25), (31, 25), (31, 29), (6, 29)], "bark", 12.5, 0.8)
    for y in (12, 16):
        k.slab(k.bar(13, y, 19, y + 1.5, 1.6), "butter", 1, 0.2, d=6)
    k.slab([(1, 12), (7, 14), (7, 17), (3, 18), (7, 19), (7, 22), (0, 19)], "sky", 2, 0.5, d=3)


def magnet():
    k.sweep(k.arc_path(16, 15, 9.5, 180, 360, 4.4, 10), "red", 6, twist=30)
    for x in (6.5, 25.5):
        k.tube((x, 15, 0), (x, 23, 0), 4.4, "red", sides=6)
        k.tube((x, 23, 0), (x, 30, 0), 4.6, "steel", sides=6)


def shield():
    outer = [(16, 2), (29, 6), (28, 18), (16, 31), (4, 18), (3, 6)]
    k.slab(outer, "gold", 5, 1.2)
    k.slab([(16, 5.5), (26, 8.5), (25, 17), (16, 27), (7, 17), (6, 8.5)], "violet", 3, 1.0, d=3,
           apex=(16, 15, 3))
    skull_head(16, 15, 0.56, d=4)


def glove():
    """A boxing glove: the item that knocks enemies back."""
    start = set(k.collection().objects)
    k.ball(18, 12, 11.5, "red", squash=(1.05, 1.0, 0.9), detail=2)
    k.ball(9, 17, 5.8, "coral", d=6, squash=(0.9, 1.25, 0.9), detail=2, rot=-30)
    k.slab([(10, 18), (26, 18), (23, 26), (12, 26)], "red", 12, 2.0)
    k.slab([(10.5, 23), (25, 23), (25, 31), (10.5, 31)], "cream", 14, 1.4)
    k.slab([(10, 26), (25.5, 26), (25.5, 28), (10, 28)], "violet", 15, 0.4)
    k.turn(set(k.collection().objects) - start, roll=18)


def fist():
    """A punching fist: four rounded fingers curled down with the thumb locked across them."""
    start = set(k.collection().objects)
    k.slab([(6, 10), (26, 10), (26, 21), (22, 26), (10, 26), (6, 21)], "orange", 9, 2.0)
    for i, top in enumerate((6, 4, 4.5, 7)):
        x = 5.5 + i * 5.4
        k.slab([(x, top + 2), (x + 1.5, top), (x + 3.4, top), (x + 4.8, top + 2), (x + 4.8, 18), (x, 18)], "peach", 9, 1.5,
               d=3.5)
    k.sweep([(4.5, 17, 3.4), (11, 20.5, 3.6), (20, 20.5, 2.8)], "peach", 7, d=9)
    k.slab([(9.5, 25), (22.5, 25), (23.5, 31), (8.5, 31)], "indigo", 11, 1.0)
    k.slab([(9, 26), (23, 26), (23, 28), (9, 28)], "gold", 12, 0.4)
    k.turn(set(k.collection().objects) - start, roll=-8)


def dice():
    start = set(k.collection().objects)
    k.slab([(5, 5), (27, 5), (27, 27), (5, 27)], "cream", 22, 2.6)
    for x, y in ((11, 11), (16, 16), (21, 21), (21, 11), (11, 21)):
        k.ball(x, y, 2.3, "red", d=10.6, squash=(1, 1, 0.5))
    for x, d in ((11, -5), (21, 5)):
        k.ball(x, 5.2, 2.3, "ink", d=d, squash=(1, 0.5, 1))
    for y, d in ((10, -5), (16, 0), (22, 5)):
        k.ball(26.8, y, 2.2, "ink", d=d, squash=(0.5, 1, 1))
    k.turn(set(k.collection().objects) - start, yaw=-22, pitch=16)


def arrowhead():
    start = set(k.collection().objects)
    k.tube((16, 14, 0), (16, 31, 0), 1.7, "wood")
    k.slab([(16, 0), (26, 16), (19, 14), (16, 18), (13, 14), (6, 16)], "steel", 4, 1.2, apex=(16, 10, 3))
    for side in (-1, 1):
        k.slab([(16, 22), (16 + side * 7, 27), (16 + side * 7, 32), (16, 28)], "coral", 2, 0.5)
    k.turn(set(k.collection().objects) - start, roll=40)


ICONS = {f.__name__: f for f in (hammer, hourglass, boots, magnet, shield, glove, fist, dice, arrowhead)}
