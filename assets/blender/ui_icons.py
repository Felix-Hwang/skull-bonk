"""Renders every UI icon to <out_dir>/<id>.png (256 px, transparent). Run inside Blender with the asset .blend open.

    import ui_icons
    ui_icons.build(r"C:/tmp/icons")            # all icons
    ui_icons.build(r"C:/tmp/icons", ["heart"])  # a few
Then pack them with `uv run tools/pack_icons.py <out_dir>`.
"""
import os

import bpy

import icons_gear
import icons_goods
import icons_hero
import icons_menu
import icons_monsters
import icons_weapons
import ui_kit
import ui_stage

SIZE = (256, 256)
BUILDERS = {**icons_menu.ICONS, **icons_hero.ICONS, **icons_weapons.ICONS, **icons_gear.ICONS, **icons_goods.ICONS,
            **icons_monsters.ICONS}
# Flat symbols face the camera almost head on; objects get a three-quarter view.
FLAT = {"pause", "play", "close", "up", "back", "check", "ban", "gear", "aura", "shockwave", "swirl", "frost",
        "lightning", "star", "sparkle"}


def _render_one(uid, out_dir):
    sc = bpy.context.scene
    coll = bpy.data.collections.new("ui_" + uid)
    sc.collection.children.link(coll)
    ui_kit.use(coll)
    BUILDERS[uid]()
    objects = list(coll.objects)
    yaw, pitch = (10, 10) if uid in FLAT else (22, 18)
    ui_stage.frame(objects, SIZE, yaw, pitch)
    ui_stage.render(os.path.join(out_dir, uid + ".png"))
    for ob in objects:
        ui_stage._remove(ob)
    bpy.data.collections.remove(coll)


def build(out_dir, only=None):
    os.makedirs(out_dir, exist_ok=True)
    ui_stage.open_stage()
    try:
        for uid in only or BUILDERS:
            _render_one(uid, out_dir)
    finally:
        ui_stage.close_stage()
    return len(only or BUILDERS)
