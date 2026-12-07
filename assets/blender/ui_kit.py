"""Low-poly primitives for UI art, authored on a 32x32 grid: x to the right, y downwards, depth towards the viewer.

Every primitive links its object into the collection set by `use()`.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import lib

COLORS = {
    "ink": 0x16115E, "indigo": 0x3730AA, "violet": 0x6C65D1, "lilac": 0x8F8AD6, "pale": 0xC9C6EE,
    "cream": 0xFFF3DC, "bone": 0xF4E6C8, "white": 0xFFFFFF,
    "coral": 0xFF653F, "peach": 0xFF9A7A, "wine": 0xB33A4B, "orange": 0xFF8247,
    "gold": 0xFFC85C, "butter": 0xFFE3A6, "amber": 0xF29A48,
    "green": 0x7BC950, "leaf": 0x4E9A3A, "wood": 0xA8643F, "bark": 0x74402F,
    "steel": 0xD5DEF2, "iron": 0x8E9AC4, "sky": 0x8FE6F7, "aqua": 0x3BB3DE, "red": 0xE8414F, "grey": 0x808080,
}

_target = None


def use(collection):
    global _target
    _target = collection


def collection():
    return _target


def mat(color):
    return lib.make_mat("UI_" + color, COLORS[color], 0.75)


def pos(x, y, d=0.0):
    return Vector(((x - 16) / 16, -d / 16, (16 - y) / 16))


def mesh(verts, faces, color, name="part"):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(color))
    ob = bpy.data.objects.new(name, me)
    _target.objects.link(ob)
    return ob


def _inset(pts, width):
    """Miter offset of a 2D polygon towards its inside."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sign = 1 if area > 0 else -1
    out = []
    for i in range(n):
        p, a, b = Vector(pts[i]), Vector(pts[i - 1]), Vector(pts[(i + 1) % n])
        e1, e2 = (p - a).normalized(), (b - p).normalized()
        n1, n2 = Vector((-e1.y, e1.x)) * sign, Vector((-e2.y, e2.x)) * sign
        miter = n1 + n2
        if miter.length < 1e-4:
            miter = n1
        miter.normalize()
        out.append(tuple(p + miter * (width / max(0.45, miter.dot(n1)))))
    return out


def slab(pts, color, depth=5.0, bevel=1.2, d=0.0, apex=None):
    """Chamfered prism from a 2D outline [(x, y), ...]. `apex` raises the front face to a point for gem-like facets."""
    n = len(pts)
    front = _inset(pts, bevel) if bevel else pts
    rings = [[pos(x, y, d - depth / 2) for x, y in pts],
             [pos(x, y, d + depth / 2 - bevel) for x, y in pts],
             [pos(x, y, d + depth / 2) for x, y in front]]
    verts = [v for ring in rings for v in ring]
    faces = [tuple(range(n))]
    for r in range(2):
        faces += [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for i in range(n)]
    if apex is None:
        faces.append(tuple(range(2 * n, 3 * n)))
    else:
        cx, cy = apex[0], apex[1]
        verts.append(pos(cx, cy, d + depth / 2 + apex[2]))
        faces += [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
    return mesh(verts, faces, color)


def ngon(cx, cy, r, n, rot=-90.0, ry=None):
    ry = r if ry is None else ry
    return [(cx + math.cos(math.radians(rot + i * 360 / n)) * r, cy + math.sin(math.radians(rot + i * 360 / n)) * ry)
            for i in range(n)]


def star(cx, cy, outer, inner, n, rot=-90.0):
    return [(cx + math.cos(math.radians(rot + i * 180 / n)) * (inner if i % 2 else outer),
             cy + math.sin(math.radians(rot + i * 180 / n)) * (inner if i % 2 else outer)) for i in range(n * 2)]


def bar(x1, y1, x2, y2, w):
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1
    nx, ny = -dy / length * w / 2, dx / length * w / 2
    return [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)]


def ball(x, y, r, color, d=0.0, squash=(1, 1, 1), detail=1, rot=0.0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=r / 16)
    me = bpy.data.meshes.new("ball")
    bm.to_mesh(me)
    bm.free()
    me.transform(Matrix.Diagonal((squash[0], squash[2], squash[1], 1)))
    me.materials.append(mat(color))
    ob = bpy.data.objects.new("ball", me)
    ob.location = pos(x, y, d)
    ob.rotation_euler = (0, math.radians(rot), 0)
    _target.objects.link(ob)
    return ob


def tube(a, b, r1, color, r2=None, sides=6, twist=0.0):
    """Cylinder or cone between two grid points (x, y, d)."""
    r2 = r1 if r2 is None else r2
    p, q = pos(*a), pos(*b)
    axis = (q - p).normalized()
    side = axis.orthogonal().normalized()
    other = axis.cross(side)
    verts, faces = [], []
    for centre, radius in ((p, r1), (q, r2)):
        for i in range(sides):
            t = math.radians(twist) + i * 2 * math.pi / sides
            verts.append(centre + (side * math.cos(t) + other * math.sin(t)) * (radius / 16))
    faces += [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)]
    faces += [tuple(range(sides)), tuple(range(sides, 2 * sides))]
    return mesh(verts, faces, color)


def lathe(x, profile, color, sides=8, d=0.0, twist=22.5):
    """Revolves [(radius, y), ...] around the vertical axis at x."""
    verts, faces = [], []
    for radius, y in profile:
        for i in range(sides):
            t = math.radians(twist) + i * 2 * math.pi / sides
            verts.append(pos(x + math.cos(t) * radius, y, d + math.sin(t) * radius))
    for r in range(len(profile) - 1):
        faces += [(r * sides + i, r * sides + (i + 1) % sides, (r + 1) * sides + (i + 1) % sides, (r + 1) * sides + i)
                  for i in range(sides)]
    faces += [tuple(range(sides)), tuple(range((len(profile) - 1) * sides, len(profile) * sides))]
    return mesh(verts, faces, color)


def sweep(path, color, sides=6, d=0.0, twist=0.0):
    """Tube along [(x, y, radius), ...] in the picture plane; used for rings, hooks and curved bodies."""
    verts, faces = [], []
    n = len(path)
    for i, (x, y, radius) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(n - 1, i + 1)]
        tangent = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        normal = Vector((-tangent.y, tangent.x))
        for s in range(sides):
            t = math.radians(twist) + s * 2 * math.pi / sides
            verts.append(pos(x + normal.x * math.cos(t) * radius, y + normal.y * math.cos(t) * radius,
                             d + math.sin(t) * radius))
    for r in range(n - 1):
        faces += [(r * sides + i, r * sides + (i + 1) % sides, (r + 1) * sides + (i + 1) % sides, (r + 1) * sides + i)
                  for i in range(sides)]
    faces += [tuple(range(sides)), tuple(range((n - 1) * sides, n * sides))]
    return mesh(verts, faces, color)


def arc_path(cx, cy, r, a0, a1, width, steps=10):
    return [(cx + math.cos(math.radians(a0 + (a1 - a0) * i / steps)) * r,
             cy + math.sin(math.radians(a0 + (a1 - a0) * i / steps)) * r, width) for i in range(steps + 1)]


def place(objects, x, y, scale, d=0.0):
    """Shrinks a finished group and moves its centre to a grid point."""
    move = Matrix.Translation(pos(x, y, d)) @ Matrix.Scale(scale, 4)
    bpy.context.view_layer.update()
    for ob in objects:
        ob.matrix_world = move @ ob.matrix_world


def turn(objects, yaw=0.0, pitch=0.0, roll=0.0):
    """Rotates a finished group around the icon centre (degrees)."""
    spin = (Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(pitch), 4, "X")
            @ Matrix.Rotation(math.radians(roll), 4, "Y"))
    bpy.context.view_layer.update()
    for ob in objects:
        ob.matrix_world = spin @ ob.matrix_world
