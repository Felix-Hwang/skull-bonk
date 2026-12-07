"""Soft-lit review renders of rigged characters, in a scene of their own that is removed afterwards.

    import studio
    studio.shoot([("Skeleton", "Skeleton_Low", None, 0)], r"C:/tmp/skeleton.png")
"""
import math

import bpy
from mathutils import Matrix, Vector

SKY = (0.80, 0.84, 0.92, 1)
BACKDROP = 0.55


def posed(arm_name, mesh_name, action, frame, coll):
    """A static copy of the mesh frozen in one pose."""
    arm, mesh = bpy.data.objects[arm_name], bpy.data.objects[mesh_name]
    hidden = [c for c in mesh.users_collection if c.hide_viewport]
    for c in hidden:
        c.hide_viewport = False
    tracks = list(arm.animation_data.nla_tracks) if arm.animation_data else []
    muted = [t.mute for t in tracks]
    for t in tracks:
        t.mute = True
    arm.data.pose_position = "POSE" if action else "REST"
    for bone in arm.pose.bones:
        bone.matrix_basis = Matrix()
    if arm.animation_data:
        arm.animation_data.action = bpy.data.actions.get(action) if action else None
    bpy.context.scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mesh.evaluated_get(dg), depsgraph=dg)
    if arm.animation_data:
        arm.animation_data.action = None
    arm.data.pose_position = "POSE"
    for t, m in zip(tracks, muted):
        t.mute = m
    for c in hidden:
        c.hide_viewport = True
    ob = bpy.data.objects.new(arm_name + "_shot", me)
    coll.objects.link(ob)
    return ob


def _lights(sc):
    world = bpy.data.worlds.new("StudioSky")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = SKY
    bg.inputs[1].default_value = 0.5
    sc.world = world
    for name, strength, angle, direction, color in (("key", 1.7, 40, (-0.55, -0.7, 0.75), (1.0, 0.96, 0.9)),
                                                    ("fill", 0.7, 90, (0.8, -0.45, 0.2), (0.88, 0.92, 1.0))):
        data = bpy.data.lights.new(name, "SUN")
        data.energy, data.angle, data.color = strength, math.radians(angle), color
        ob = bpy.data.objects.new(name, data)
        ob.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
        sc.collection.objects.link(ob)


def _floor(sc):
    me = bpy.data.meshes.new("floor")
    me.from_pydata([(-60, -40, -0.002), (60, -40, -0.002), (60, 60, -0.002), (-60, 60, -0.002)], [], [(0, 1, 2, 3)])
    mat = bpy.data.materials.new("StudioFloor")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (BACKDROP, BACKDROP, BACKDROP, 1)
    me.materials.append(mat)
    ob = bpy.data.objects.new("floor", me)
    sc.collection.objects.link(ob)
    return ob


def _camera(sc, objects, yaw, pitch, aspect, margin):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objects for c in o.bound_box]
    centre = Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])
    a, p = math.radians(yaw), math.radians(pitch)
    back = Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))
    right = Vector((math.cos(a), math.sin(a), 0))
    up = back.cross(right)
    wide = 2 * max(abs((q - centre).dot(right)) for q in pts)
    tall = 2 * max(abs((q - centre).dot(up)) for q in pts)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(wide, tall * aspect) * margin
    cam.data.clip_end = 400
    cam.location = centre + back * 60
    cam.rotation_euler = (-back).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam


def shoot(subjects, path, size=(1400, 900), yaw=18.0, pitch=12.0, gap=0.3, columns=None, margin=1.12, samples=48):
    """subjects: (armature, mesh, action, frame). Laid out left to right, or in rows when 'columns' is set."""
    previous = bpy.context.window.scene
    copies = []
    for arm, mesh, action, frame in subjects:
        copies.append(posed(arm, mesh, action, frame, previous.collection))
    sc = bpy.data.scenes.new("StudioShot")
    columns = columns or len(copies)
    boxes = [[Vector(c) for c in ob.bound_box] for ob in copies]
    cell_w = max(max(v.x for v in b) - min(v.x for v in b) for b in boxes) + gap
    cell_d = max(max(v.y for v in b) - min(v.y for v in b) for b in boxes) + gap * 6
    for i, (ob, box) in enumerate(zip(copies, boxes)):
        previous.collection.objects.unlink(ob)
        sc.collection.objects.link(ob)
        mid = (max(v.x for v in box) + min(v.x for v in box)) / 2
        turn = Matrix.Rotation(math.radians(yaw * 0.4), 4, "Z")
        ob.matrix_world = Matrix.Translation((i % columns * cell_w - mid, (i // columns) * cell_d, 0)) @ turn
    bpy.context.window.scene = sc
    _lights(sc)
    _camera(sc, copies, yaw * 0.6, pitch, size[0] / size[1], margin)
    floor = _floor(sc)
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.context.window.scene = previous
    world = sc.world
    for ob in [*copies, floor, *[o for o in sc.collection.objects if o.type in ("LIGHT", "CAMERA")]]:
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.scenes.remove(sc)
    bpy.data.worlds.remove(world)
    return path
