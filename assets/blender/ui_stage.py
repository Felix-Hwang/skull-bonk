"""A throwaway scene with the shared camera and lighting for all UI renders. The open .blend scene is left alone."""
import math

import bpy
from mathutils import Vector

SCENE = "UIStage"
LIGHTS = (("key", 2.3, 25, (-0.55, -0.7, 0.75), (1.0, 0.96, 0.9)),
          ("fill", 0.8, 80, (0.85, -0.5, 0.05), (0.84, 0.86, 1.0)),
          ("rim", 1.2, 30, (0.3, 0.6, 0.6), (1.0, 0.9, 0.75)))


def _engine(sc):
    for engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = engine
            return
        except TypeError:
            continue


def _world(sc, ambient):
    world = bpy.data.worlds.new("UISky")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.9, 0.9, 1.0, 1)
    bg.inputs[1].default_value = ambient
    sc.world = world


def _sun(sc, name, energy, angle, direction, color):
    data = bpy.data.lights.new("ui_" + name, "SUN")
    data.energy, data.angle, data.color = energy, math.radians(angle), color
    ob = bpy.data.objects.new("ui_" + name, data)
    ob.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
    sc.collection.objects.link(ob)


def open_stage(lights=LIGHTS, ambient=0.5):
    close_stage()
    previous = bpy.context.window.scene
    sc = bpy.data.scenes.new(SCENE)
    sc["previous"] = previous.name
    bpy.context.window.scene = sc
    _engine(sc)
    _world(sc, ambient)
    for light in lights:
        _sun(sc, *light)
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("ui_cam", bpy.data.cameras.new("ui_cam"))
    cam.data.type = "ORTHO"
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc


def _remove(ob):
    data = ob.data
    bpy.data.objects.remove(ob, do_unlink=True)
    if data is not None and data.users == 0:
        bpy.data.batch_remove([data])


def close_stage():
    sc = bpy.data.scenes.get(SCENE)
    if not sc:
        return
    previous = bpy.data.scenes.get(sc.get("previous", "")) or next(s for s in bpy.data.scenes if s != sc)
    bpy.context.window.scene = previous
    for ob in list(sc.collection.all_objects):
        _remove(ob)
    for coll in list(sc.collection.children):
        bpy.data.collections.remove(coll)
    world = sc.world
    bpy.data.scenes.remove(sc)
    if world and world.users == 0:
        bpy.data.worlds.remove(world)


def frame(objects, size, yaw=16.0, pitch=14.0, margin=1.04):
    """Points the orthographic camera at the objects so they fill the picture."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    a, p = math.radians(yaw), math.radians(pitch)
    back = Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))
    right = Vector((math.cos(a), math.sin(a), 0))
    up = back.cross(right)
    pts = [o.matrix_world @ v.co for o in objects for v in o.data.vertices]
    xs, ys, zs = ([q.dot(axis) for q in pts] for axis in (right, up, back))
    centre = right * (min(xs) + max(xs)) / 2 + up * (min(ys) + max(ys)) / 2 + back * (min(zs) + max(zs)) / 2
    wide, tall = max(xs) - min(xs), max(ys) - min(ys)
    cam = sc.camera
    cam.data.ortho_scale = max(wide, tall * size[0] / size[1]) * margin
    cam.location = centre + back * 20
    cam.rotation_euler = (-back).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
