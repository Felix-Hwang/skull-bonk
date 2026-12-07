"""The skull, hearts, souls and bones: symbols that identify the hero and the run."""
import ui_kit as k


def skull_head(cx=16.0, cy=16.0, s=1.0, d=0.0, color="cream", socket="ink"):
    def at(x, y):
        return cx + x * s, cy + y * s

    k.ball(*at(0, -3), 12.5 * s, color, d=d, squash=(1.06, 0.95, 0.9), detail=2)
    k.slab([at(-8, 2), at(8, 2), at(7, 10), at(4, 13.5), at(-4, 13.5), at(-7, 10)], color, 11 * s, 1.6 * s, d=d + 3 * s)
    for side in (-1, 1):
        k.slab([at(side * 9.5, -4), at(side * 2.2, -1.5), at(side * 2.8, 4), at(side * 7.5, 4.5), at(side * 10, 1)],
               socket, 3 * s, 0.5 * s, d=d + 10.0 * s)
    k.slab([at(0, 3.5), at(2.2, 7.5), at(-2.2, 7.5)], socket, 2 * s, 0.3 * s, d=d + 9.2 * s)
    for x in (-2.6, 0, 2.6):
        k.slab([at(x - 0.5, 9.5), at(x + 0.5, 9.5), at(x + 0.5, 13.8), at(x - 0.5, 13.8)], socket, 1, 0, d=d + 8.7 * s)


def skull():
    skull_head()


def bone_stick(x1, y1, x2, y2, width=5.5, d=0.0, color="cream"):
    dx, dy = x2 - x1, y2 - y1
    length = (dx * dx + dy * dy) ** 0.5
    nx, ny = -dy / length, dx / length
    k.tube((x1, y1, d), (x2, y2, d), width / 2, color, sides=7)
    for x, y in ((x1, y1), (x2, y2)):
        for side in (-1, 1):
            k.ball(x + nx * side * width * 0.52, y + ny * side * width * 0.52, width * 0.66, color, d=d)


def bone():
    bone_stick(8, 24, 24, 8, 6.5)


def bones():
    bone_stick(5, 20, 19, 6, 5, d=-3, color="bone")
    bone_stick(13, 27, 27, 13, 5, d=3)


def heart_shape():
    outline = [(16, 9), (20, 4.5), (25.5, 4), (30, 8), (30.5, 14), (26, 20.5), (16, 30), (6, 20.5), (1.5, 14),
               (2, 8), (6.5, 4), (12, 4.5)]
    k.slab(outline, "red", 7, 2.4, apex=(16, 15, 4.5))
    k.ball(8.5, 10, 2.6, "peach", d=7, squash=(1.2, 0.9, 0.5), rot=-35)


def heart():
    heart_shape()


def thickbone():
    """Max health: a chunky bone carrying a small heart."""
    bone_stick(7, 23, 23, 7, 8, d=-2)
    start = set(k.collection().objects)
    heart_shape()
    k.place(set(k.collection().objects) - start, 23, 23, 0.52, d=6)


def scholar():
    skull_head(16, 19, 0.82)
    k.lathe(16, [(7, 12), (7.5, 8)], "indigo", 8, d=1)
    start = set(k.collection().objects)
    k.slab([(16, 1), (31, 7), (16, 13), (1, 7)], "violet", 2.5, 0.6)
    k.turn(set(k.collection().objects) - start, pitch=22)
    k.sweep([(16, 7, 0.8), (26, 8, 0.8), (27, 17, 0.8)], "gold", 5, d=7)
    k.lathe(27, [(1.2, 16), (2.6, 22)], "gold", 6, d=7)


def soul():
    k.slab([(16, 1), (26, 13), (22, 22), (16, 31), (10, 22), (6, 13)], "gold", 5, 1.0, apex=(16, 15, 7))
    for x, y, s in ((5, 25, 3.4), (28, 7, 2.8)):
        k.slab(k.ngon(x, y, s, 4, ry=s * 1.5), "butter", 2, 0.4, apex=(x, y, 2.5))


ICONS = {f.__name__: f for f in (skull, bone, bones, thickbone, scholar, heart, soul)}
