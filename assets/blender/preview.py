"""Isolate objects in the live scene and render turntable-style contact sheets with Workbench.

    import preview
    preview.show(["Skeleton_Low"])
    preview.sheet(["Skeleton_Low"], r"C:/tmp/out.png")
    preview.restore()
"""

import bpy
from mathutils import Vector

_saved = {}
VIEWS = {"front": (0, -1, 0.25), "side": (1, 0, 0.25), "back": (0, 1, 0.25), "three": (0.75, -1, 0.45), "top": (0, -0.2, 1)}


def _layer_collections(lc):
    yield lc
    for c in lc.children:
        yield from _layer_collections(c)


def show(names):
    keep = {bpy.data.objects[n] for n in names}
    view = bpy.context.view_layer
    for lc in _layer_collections(view.layer_collection):
        _saved["lc:" + lc.name] = lc.hide_viewport
        lc.hide_viewport = False
    for o in view.objects:
        _saved["ob:" + o.name] = (o.hide_viewport, o.hide_get())
        o.hide_viewport = False
        o.hide_set(o not in keep and o.type not in ("LIGHT", "CAMERA"))


def restore():
    view = bpy.context.view_layer
    for lc in _layer_collections(view.layer_collection):
        key = "lc:" + lc.name
        if key in _saved:
            lc.hide_viewport = _saved[key]
    for key, val in _saved.items():
        if key.startswith("ob:") and key[3:] in bpy.data.objects:
            o = bpy.data.objects[key[3:]]
            o.hide_viewport = val[0]
            o.hide_set(val[1])
    _saved.clear()


def _bounds(names):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    dg = bpy.context.evaluated_depsgraph_get()
    for n in names:
        ob = bpy.data.objects[n].evaluated_get(dg)
        for corner in ob.bound_box:
            w = ob.matrix_world @ Vector(corner)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    return lo, hi


def _setup(size):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.film_transparent = False
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "VERTEX"
    sh.show_shadows = False
    sh.show_cavity = False
    sh.background_type = "VIEWPORT"
    sh.background_color = (0.62, 0.7, 0.55)
    sc.display.shading.studio_light = "studio.sl"
    sc.view_settings.view_transform = "Standard"
    return sc


def sheet(names, path, views=("front", "three", "side", "back"), size=420, color="VERTEX"):
    """Render each view and tile them in one PNG."""
    sc = _setup(size)
    sc.display.shading.color_type = color
    lo, hi = _bounds(names)
    centre, radius = (lo + hi) / 2, max((hi - lo).length / 2, 0.1)
    cam = bpy.data.objects.get("_pv_cam") or bpy.data.objects.new("_pv_cam", bpy.data.cameras.new("_pv_cam"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = radius * 2.15
    cam.data.clip_end = 1000
    sc.camera = cam
    tiles = []
    for v in views:
        d = Vector(VIEWS[v]).normalized()
        cam.location = centre + d * (radius * 4 + 5)
        cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = path + f".{v}.png"
        bpy.ops.render.render(write_still=True)
        tiles.append(sc.render.filepath)
    imgs = [bpy.data.images.load(p) for p in tiles]
    w = size * len(imgs)
    out = bpy.data.images.new("_pv_sheet", w, size)
    px = []
    for row in range(size):
        for im in imgs:
            px += list(im.pixels[row * size * 4:(row + 1) * size * 4])
    out.pixels = px
    out.filepath_raw = path
    out.file_format = "PNG"
    out.save()
    for im in imgs + [out]:
        bpy.data.images.remove(im)
    return path
