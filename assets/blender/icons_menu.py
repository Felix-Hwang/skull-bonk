"""Menu and button symbols: navigation, settings and screen headers."""
import ui_kit as k


def pause():
    for x in (7, 18):
        k.slab([(x, 5), (x + 7, 5), (x + 7, 27), (x, 27)], "cream", 7, 1.6)


def play():
    k.slab([(7, 3), (28, 16), (7, 29)], "indigo", 8, 2.0, apex=(14, 16, 2.5))


def close():
    k.slab(k.bar(7, 7, 25, 25, 7), "cream", 6, 1.5)
    k.slab(k.bar(25, 7, 7, 25, 7), "cream", 6, 1.5, d=0.4)


def up():
    k.slab([(16, 2), (30, 17), (21, 17), (21, 29), (11, 29), (11, 17), (2, 17)], "indigo", 7, 1.6)


def back():
    k.slab([(2, 16), (16, 3), (16, 10), (30, 10), (30, 22), (16, 22), (16, 29)], "cream", 7, 1.6)


def check():
    k.slab([(2, 17), (8, 11), (13, 16), (25, 4), (31, 10), (13, 28)], "green", 7, 1.8)


def ban():
    k.sweep(k.arc_path(16, 16, 11.5, 0, 360, 3.2, 14), "red", 6)
    k.slab(k.bar(8, 8, 24, 24, 5.5), "red", 5, 1.2)


def gear():
    teeth = []
    for i in range(8):
        for angle, radius in ((-13, 14.5), (13, 14.5), (19, 10.5), (26, 10.5)):
            teeth.append(k.ngon(16, 16, radius, 1, i * 45 + angle)[0])
    k.slab(teeth, "steel", 6, 1.2)
    k.sweep(k.arc_path(16, 16, 6, 0, 360, 2.0, 10), "iron", 6, d=3)
    k.slab(k.ngon(16, 16, 4.4, 8), "ink", 2, 0.4, d=2.6)


def globe():
    k.ball(16, 16, 13.5, "aqua", detail=2)
    for x, y, sx, sy in ((11, 11, 1.2, 0.9), (20, 17, 0.9, 1.3), (12, 22, 1.0, 0.7), (22, 9, 0.8, 0.6)):
        k.ball(x, y, 5, "green", d=10.2, squash=(sx, sy, 0.4))


def book():
    for side in (-1, 1):
        k.slab([(16, 8), (16 + side * 14.5, 5), (16 + side * 14.5, 25), (16, 28)], "wine", 4, 1.0)
        k.slab([(16, 9), (16 + side * 12.5, 6.5), (16 + side * 12.5, 22.5), (16, 25)], "cream", 3, 0.8, d=3)
        for y in (11.5, 15.5, 19.5):
            k.slab(k.bar(16 + side * 3, y + 0.5, 16 + side * 10, y - 1, 1.6), "violet", 1, 0.2, d=4.8)
    k.slab([(15, 9), (17, 9), (17, 31), (16, 29), (15, 31)], "coral", 1.5, 0.3, d=4.6)


def trophy():
    k.lathe(16, [(8.5, 3), (9.5, 5), (8.5, 12), (4.5, 18), (2.2, 19), (2.2, 23), (5, 25)], "gold")
    k.lathe(16, [(7.5, 25), (8, 30)], "wine", 8)
    k.lathe(16, [(9.8, 3), (9.8, 5.4)], "butter")
    for side in (-1, 1):
        k.sweep(k.arc_path(16 + side * 8, 9.5, 4.6, -90, -90 + side * 175, 1.5, 7), "amber", 5)
    k.slab(k.star(16, 10, 4.2, 1.9, 5), "butter", 1.5, 0.4, d=8.8)


def crown():
    k.slab([(3, 24), (2, 7), (10, 14), (16, 3), (22, 14), (30, 7), (29, 24)], "gold", 7, 1.6)
    k.slab([(2.5, 23), (29.5, 23), (29.5, 29), (2.5, 29)], "amber", 9, 1.4)
    for x, y in ((2, 7), (16, 3), (30, 7)):
        k.ball(x, y, 2.4, "butter")
    k.slab(k.ngon(16, 18, 3.4, 4), "red", 2, 0.6, d=4.5, apex=(16, 18, 1.5))
    for x in (8, 24):
        k.slab(k.ngon(x, 26, 1.8, 4), "sky", 2, 0.4, d=5)


def star():
    k.slab(k.star(16, 17, 15, 7, 5), "gold", 5, 1.0, apex=(16, 17, 5))


def sparkle():
    k.slab(k.star(14, 18, 14, 4, 4), "butter", 4, 0.6, apex=(14, 18, 5))
    k.slab(k.star(26, 7, 7, 2, 4), "gold", 3, 0.4, apex=(26, 7, 3))
    k.slab(k.star(27, 25, 4.5, 1.4, 4), "white", 2, 0.2, apex=(27, 25, 2))


def gift():
    k.slab([(4, 14), (28, 14), (28, 29), (4, 29)], "coral", 14, 1.4)
    k.slab([(2, 9), (30, 9), (30, 15), (2, 15)], "orange", 17, 1.4)
    k.slab([(13, 9), (19, 9), (19, 29), (13, 29)], "gold", 18, 0.8)
    for side in (-1, 1):
        k.slab([(16, 9), (16 + side * 10, 2), (16 + side * 11, 8)], "butter", 5, 1.0, d=2)
    k.ball(16, 8, 2.8, "gold", d=3)


def chest():
    k.slab([(3, 16), (29, 16), (29, 29), (3, 29)], "wood", 15, 1.4)
    k.slab([(3, 16), (4, 10), (8, 6), (24, 6), (28, 10), (29, 16)], "wood", 15, 1.4)
    for x in (4, 24.5):
        k.slab([(x, 6.5), (x + 3.5, 6.5), (x + 3.5, 29.5), (x, 29.5)], "gold", 17, 0.7)
    k.slab([(2.5, 15), (29.5, 15), (29.5, 18), (2.5, 18)], "amber", 17, 0.6)
    k.slab([(12.5, 13), (19.5, 13), (19.5, 22), (16, 24), (12.5, 22)], "gold", 3, 0.8, d=9)
    k.slab([(15, 16), (17, 16), (17, 21), (15, 21)], "ink", 1, 0.2, d=11)


def gem():
    top = [(9, 5), (23, 5), (30, 13), (16, 30), (2, 13)]
    k.slab(top, "aqua", 4, 1.0, apex=(16, 13, 7))
    k.slab([(10, 6.5), (22, 6.5), (18, 11), (14, 11)], "sky", 1.5, 0.3, d=6)


def drop():
    k.slab([(16, 2), (23, 12), (26, 19), (23.5, 26), (16, 30), (8.5, 26), (6, 19), (9, 12)], "red", 6, 1.4,
           apex=(16, 20, 5))
    k.ball(11.5, 19, 2.4, "peach", d=7, squash=(0.7, 1.4, 0.6))


ICONS = {f.__name__: f for f in (pause, play, close, up, back, check, ban, gear, globe, book, trophy, crown, star,
                                 sparkle, gift, chest, gem, drop)}
