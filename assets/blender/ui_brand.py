"""Full-colour brand renders: the 3D wordmark, the app icon layers and the off-screen pointer.

    import ui_brand
    ui_brand.build(r"C:/tmp/ui", r"C:/tmp/ui/DoHyeon.ttf")
"""
import os
import random

import bmesh
import bpy
from mathutils import Matrix

import ui_kit as k
import ui_stage
from icons_hero import skull_head

WORDS = (("SKULL", "cream", "indigo", 0.0), ("BONK", "gold", "amber", -1.14))


def _word(text, font, face, side, z):
    curve = bpy.data.curves.new(text, "FONT")
    curve.body, curve.font, curve.size = text, font, 1.3
    curve.extrude, curve.bevel_depth, curve.bevel_resolution = 0.13, 0.028, 0
    curve.resolution_u = 2
    curve.space_character = 1.08
    source = bpy.data.objects.new(text, curve)
    k.collection().objects.link(source)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(source.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(source, do_unlink=True)
    bpy.data.curves.remove(curve)
    me.materials.clear()
    me.materials.append(k.mat(face))
    me.materials.append(k.mat(side))
    for poly in me.polygons:
        poly.material_index = 0 if poly.normal.z > 0.5 else 1
        poly.use_smooth = False
    me.transform(Matrix.Translation((0, 0, z)) @ Matrix.Rotation(1.5707963, 4, "X"))
    ob = bpy.data.objects.new(text, me)
    k.collection().objects.link(ob)
    return ob


def wordmark(font_path):
    font = bpy.data.fonts.load(font_path)
    words = [_word(text, font, face, side, 0) for text, face, side, _ in WORDS]
    bpy.context.view_layer.update()
    for ob, (_, _, _, z) in zip(words, WORDS):
        ob.location.z = z
    return words


def app_art():
    skull_head(16, 14, 1.0)
    for side in (-1, 1):
        k.slab(k.ngon(16 + side * 5.8, 15.5, 2.2, 6), "gold", 2, 0.5, d=11.6)
    k.slab([(7, 26), (25, 26), (28, 30), (16, 33), (4, 30)], "coral", 10, 1.6, d=2, apex=(16, 29, 3))
    k.slab(k.star(28, 3, 5, 1.5, 4), "gold", 2, 0.4, apex=(28, 3, 2.5))


def app_background():
    rng = random.Random("app")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=5, y_segments=5, size=1.0)
    for v in bm.verts:
        if 0.99 > abs(v.co.x) and 0.99 > abs(v.co.y):
            v.co.x += rng.uniform(-0.12, 0.12)
            v.co.y += rng.uniform(-0.12, 0.12)
        v.co.z = rng.uniform(0, 0.14)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new("plate")
    bm.to_mesh(me)
    bm.free()
    me.transform(Matrix.Rotation(1.5707963, 4, "X"))
    me.materials.append(k.mat("indigo"))
    ob = bpy.data.objects.new("plate", me)
    k.collection().objects.link(ob)


def pointer():
    k.slab([(16, 1), (30, 30), (16, 23), (2, 30)], "gold", 7, 1.6, apex=(16, 19, 4))


def _shot(out_dir, name, builder, size, yaw, pitch, margin):
    sc = bpy.context.scene
    coll = bpy.data.collections.new("brand_" + name)
    sc.collection.children.link(coll)
    k.use(coll)
    builder()
    objects = list(coll.objects)
    ui_stage.frame(objects, size, yaw, pitch, margin)
    ui_stage.render(os.path.join(out_dir, name + ".png"))
    for ob in objects:
        ui_stage._remove(ob)
    bpy.data.collections.remove(coll)


def build(out_dir, font_path):
    os.makedirs(out_dir, exist_ok=True)
    ui_stage.open_stage()
    try:
        _shot(out_dir, "wordmark", lambda: wordmark(font_path), (960, 720), 9, 13, 1.02)
        _shot(out_dir, "app_art", app_art, (768, 768), 16, 12, 1.06)
        _shot(out_dir, "app_bg", app_background, (768, 768), 0, 0, 0.9)
        _shot(out_dir, "pointer", pointer, (96, 96), 0, 22, 1.06)
    finally:
        ui_stage.close_stage()
