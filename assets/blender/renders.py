"""Codex portraits (img/monsters/<id>.png, 256 px, transparent) and the 1200x630 key art (img/og.png)."""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

import lib

PORTRAITS = {"slime": "EN_slime", "bat": "EN_bat", "goblin": "EN_goblin", "mushroom": "EN_mushroom", "troll": "EN_troll",
             "zombie": "EN_zombie", "ghost": "EN_ghost", "orc": "EN_orc", "golem": "EN_golem", "dullahan": "EN_dullahan",
             "goblin_king": "GoblinKing"}
POSE = {"Skeleton": ("SK_Run", 3), "GoblinKing": ("GK_Idle", 0)}
# Armed or long-armed monsters pose mid-run so the weapon is raised and the fists clear the ground.
CARRYING = {f"EN_{uid}": (f"EN_{uid}_Run", 3) for uid in ("goblin", "mushroom", "troll", "orc", "golem", "dullahan")}
CARRYING["GoblinKing"] = POSE["GoblinKing"]
OUTLINE = (0.24, 0.15, 0.22)
SKY = 0x9ad8ff


def mesh_of(arm):
    meshes = [c for c in arm.children if c.type == 'MESH']
    for suffix in ("_Low", "_Mesh"):
        found = [c for c in meshes if c.name.endswith(suffix)]
        if found:
            return found[0]
    return meshes[0]


def posed_copy(arm_name, coll, action=None, frame=0, loc=(0, 0, 0), rot=0.0, scale=1.0):
    """A static copy of a rig's mesh frozen in one frame of an action (rest pose without one)."""
    arm = bpy.data.objects[arm_name]
    arm.animation_data.action = bpy.data.actions.get(action) if action else None
    arm.data.pose_position = 'POSE' if action else 'REST'
    for bone in arm.pose.bones:
        bone.matrix_basis = Matrix()
    src = mesh_of(arm)
    hidden = [c for c in src.users_collection if c.hide_viewport]
    for c in hidden:
        c.hide_viewport = False
    bpy.context.scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(src.evaluated_get(dg), depsgraph=dg)
    arm.animation_data.action = None
    for c in hidden:
        c.hide_viewport = True
    ob = bpy.data.objects.new(arm_name + "_Pose", me)
    coll.objects.link(ob)
    ob.matrix_world = src.matrix_world.copy()
    ob.location = Vector(loc)
    ob.rotation_euler.z = rot
    ob.scale = (scale,) * 3
    return ob


def set_engine(sc):
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = engine
            return
        except TypeError:
            continue


def setup_scene(w, h, transparent):
    sc = bpy.context.scene
    set_engine(sc)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = "Standard"
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = 'RELATIVE'
    sc.render.line_thickness = 1.4
    for ls in sc.view_layers[0].freestyle_settings.linesets:
        ls.linestyle.color = OUTLINE
        ls.select_crease = False
    world = sc.world or bpy.data.worlds.new("World")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = lib.hexcol(SKY)
    bg.inputs[1].default_value = 0.55


def light_rig(coll):
    out = []
    for name, kind, energy, rot, color in (("Key", 'SUN', 2.5, (0.8, 0.25, -0.5), (1.0, 0.95, 0.85)),
                                           ("Rim", 'SUN', 1.8, (-1.1, 0.0, 2.6), (0.85, 0.92, 1.0))):
        data = bpy.data.lights.new(name, kind)
        data.energy, data.color = energy, color
        ob = bpy.data.objects.new(name, data)
        ob.rotation_euler = rot
        coll.objects.link(ob)
        out.append(ob)
    return out


def bounds(objs):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def aim_camera(coll, target, direction, fill=1.0, lens=50):
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.lens = lens
    coll.objects.link(cam)
    lo, hi = bounds(target)
    center, size = (lo + hi) / 2, (hi - lo).length
    dist = size / fill / (2 * math.tan(cam.data.angle / 2))
    cam.location = center + Vector(direction).normalized() * dist
    cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = cam
    return cam


def isolate(keep):
    """Hide everything from the render except keep; returns a restore function."""
    state = {o: o.hide_render for o in bpy.data.objects}
    for o in bpy.data.objects:
        o.hide_render = o not in keep
    return lambda: [setattr(o, "hide_render", v) for o, v in state.items() if o.name in bpy.data.objects]


def render_to(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def portrait(uid, arm_name, coll, out_dir):
    ob = posed_copy(arm_name, coll, *CARRYING.get(arm_name, (None, 0)))
    lights = light_rig(coll)
    cam = aim_camera(coll, [ob], (0.45, -1, 0.3), fill=1.05)
    restore = isolate([ob, cam, *lights])
    render_to(os.path.join(out_dir, "monsters", f"{uid}.png"))
    restore()


KEY_ART = [("Skeleton", (0, 0, 0), 0.25, 1.15), ("GoblinKing", (0.6, 6.0, 0), -0.1, 0.8),
           ("EN_slime", (-2.5, 0.2, 0), 0.6, 1.0), ("EN_ghost", (3.6, 1.8, 0.4), -0.6, 1.0),
           ("EN_mushroom", (-1.6, 2.2, 0), 0.4, 1.0), ("EN_bat", (1.9, -0.4, 1.5), -0.4, 1.0),
           ("EN_orc", (3.4, 4.2, 0), -0.6, 1.0), ("EN_zombie", (-3.6, 3.4, 0), 0.6, 1.0),
           ("EN_goblin", (-2.3, 4.6, 0), 0.3, 1.0), ("EN_golem", (-5.2, 6.0, 0), 0.5, 1.0),
           ("EN_troll", (5.6, 6.4, 0), -0.5, 1.0)]


def key_art(coll, out_dir):
    actors = [posed_copy(name, coll, *POSE.get(name, (f"{name}_Run", 3)), loc=loc, rot=rot, scale=s)
              for name, loc, rot, s in KEY_ART]
    ground = bpy.data.objects.new("Ground", bpy.data.meshes.new("Ground"))
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=40)
    bm.to_mesh(ground.data)
    bm.free()
    ground.data.materials.append(lib.make_mat("KA_Grass", 0x5aa844, 0.9))
    coll.objects.link(ground)
    props = []
    for name, loc, rot in (("tree_round", (-7, 9, 0), 0.3), ("tree_pine", (7, 10, 0), 0.0), ("bush", (5, 3, 0), 0.5),
                           ("bush", (-5.5, 1, 0), 1.2), ("tree_round", (9, 4, 0), 1.0), ("rock_big", (-8, 4, 0), 0.4)):
        p = bpy.data.objects.new(name + "_KA", bpy.data.objects[name].data)
        p.location, p.rotation_euler.z = loc, rot
        coll.objects.link(p)
        props.append(p)
    lights = light_rig(coll)
    cam = aim_camera(coll, actors, (0.1, -1, 0.42), fill=1.15, lens=40)
    restore = isolate([*actors, ground, *props, cam, *lights])
    render_to(os.path.join(out_dir, "og.png"))
    restore()


def build(out_dir):
    coll = lib.get_coll("Renders", clear=True)
    setup_scene(256, 256, True)
    for uid, arm_name in PORTRAITS.items():
        portrait(uid, arm_name, lib.get_coll("Renders", clear=True), out_dir)
    setup_scene(1200, 630, False)
    # Outlines turn the small faces in the wide shot to mud.
    bpy.context.scene.render.use_freestyle = False
    key_art(lib.get_coll("Renders", clear=True), out_dir)
    lib.hide_coll(coll.name)
    return sorted(os.listdir(os.path.join(out_dir, "monsters"))) + ["og.png"]
