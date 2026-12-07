"""Entry point. Run inside Blender with characters.blend open:

    exec(open(r"C:/Source/SkullBonk/assets/blender/build_all.py").read())

Steps can be run on their own: build_all.run(["props", "pickups"]).
"""
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"C:\Source\SkullBonk\assets\blender"
ROOT = os.path.dirname(HERE)
MODELS = os.path.join(ROOT, "models")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy  # noqa: E402

import lib  # noqa: E402

MODULES = ["facet", "shapes", "lib", "builders", "inspect_rest", "paint",
           "sculpt", "sculpt_parts", "sculpt_face", "sculpt_hands", "sculpt_weapons", "sculpt_body",
           "skeleton_skull", "skeleton_limbs", "skeleton_mesh",
           "props", "props_trim", "props_town", "props_village", "props_wild", "props_extra", "props_nature", "props_detail",
           "props_cover", "pickups", "goblin_king_body", "goblin_king_head", "goblin_king_limbs", "goblin_king", "goblin_king_anims", "map_shapes", "map_terrain", "map_layout",
           "map_colors", "map_mesh", "map_regions", "map_dress", "map_village", "map_cover", "map_build", "bake_vat",
           "enemy_rig", "mon_goblin", "mon_slime", "mon_bat", "mon_mushroom", "mon_ghost", "mon_troll", "mon_zombie",
           "mon_orc", "mon_golem", "mon_dullahan", "monsters", "characters", "skeleton_clearance", "skeleton_poses", "renders",
           "vfx", "vfx_atlas"]


def reload_all():
    for name in MODULES:
        importlib.reload(importlib.import_module(name))


def setup_view():
    sc = bpy.context.scene
    sc.render.fps = 24
    sc.view_settings.view_transform = "Standard"
    for name in ("Skeleton", "Goblin"):
        lib.hide_coll(name)


def step_props():
    import props
    import props_town  # noqa: F401  (registers props)
    import props_village  # noqa: F401
    import props_wild  # noqa: F401
    import props_extra  # noqa: F401
    import props_nature  # noqa: F401
    import props_detail  # noqa: F401
    import props_cover  # noqa: F401
    objs = props.build()
    lib.export_glb(list(objs.values()), os.path.join(MODELS, "props.glb"), export_animations=False)
    lib.hide_coll("Props")
    return objs


def step_pickups():
    import pickups
    objs = pickups.build()
    lib.export_glb(list(objs.values()), os.path.join(MODELS, "pickups.glb"), export_animations=False)
    lib.hide_coll("Pickups")


def export_rig(arm, mesh, filename):
    lib.export_glb([arm, mesh], os.path.join(MODELS, filename), export_animations=True,
                   export_animation_mode='NLA_TRACKS', export_anim_slide_to_zero=True, export_force_sampling=True,
                   export_skins=True, export_def_bones=True, export_materials='EXPORT')


def step_characters():
    """Flat-shaded low-poly copies of the hand-made skeleton and goblin; the originals are left as they are."""
    import characters
    import skeleton_clearance
    import skeleton_poses
    out = characters.build()
    skeleton_clearance.apply()
    skeleton_poses.build(out["Skeleton"][0])
    for name, filename in (("Skeleton", "skeleton.glb"), ("Goblin", "goblin.glb")):
        arm, mesh = out[name]
        arm.data.pose_position = 'POSE'
        export_rig(arm, mesh, filename)
        lib.hide_coll(name)
    return {name: len(mesh.data.vertices) for name, (_, mesh) in out.items()}


def step_boss():
    import goblin_king
    import goblin_king_anims
    arm, mesh = goblin_king.build()
    clips = goblin_king_anims.build(arm)
    lib.push_nla(arm, clips)
    export_rig(arm, mesh, "goblin_king.glb")
    lib.hide_coll("GoblinKing")


def step_map():
    import map_build
    props = {o.name: o for o in bpy.data.collections["Props"].objects}
    objs, meta = map_build.build(props, MODELS)
    lib.export_glb(objs, os.path.join(MODELS, "map.glb"), export_animations=False,
                   export_meshopt_compression_enable=True)
    return meta


def step_enemies(ids=None):
    import enemy_rig
    import monsters as registry
    monsters = registry.load()
    counts = {}
    for uid in ids or monsters:
        data, parts, anims = monsters[uid]
        arm, mesh = enemy_rig.make_rig(uid, data["spec"], parts, data["colors"])
        run_act, attack_act = anims(arm)
        counts[uid] = enemy_rig.bake_monster(uid, arm, mesh, run_act.name, attack_act.name, MODELS)
        lib.hide_coll(f"Enemy_{uid}")
        lib.hide_coll(f"enemy_{uid}_vat")
    with open(os.path.join(MODELS, "enemies.json"), "w") as f:
        json.dump({"baked": list(monsters)}, f)
    return counts


def step_vfx():
    import vfx
    import vfx_atlas
    objs = vfx.build()
    lib.export_glb(list(objs.values()), os.path.join(MODELS, "fx.glb"), export_animations=False)
    lib.hide_coll("VFX")
    vfx_atlas.build(os.path.join(MODELS, "fx_atlas.webp"))
    return {name: len(o.data.polygons) for name, o in objs.items()}


STEPS = {"characters": step_characters, "props": step_props, "pickups": step_pickups, "boss": step_boss,
         "map": step_map, "enemies": step_enemies, "vfx": step_vfx}


def run(steps=tuple(STEPS)):
    reload_all()
    setup_view()
    results = {}
    for s in steps:
        results[s] = STEPS[s]()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "skull_bonk_assets.blend"))
        print("done:", s)
    return results
