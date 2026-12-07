"""Monster icons cut from the in-game rigs, so every face matches the creature that attacks you."""
import bmesh
import bpy

import studio
import ui_kit as k

# icon id: (rig id, share of the height kept from the top, action, frame)
MONSTERS = {"slime": ("slime", 1.0, None, 0), "bat": ("bat", 1.0, "Run", 3), "goblin": ("goblin", 0.56, None, 0),
            "orc": ("orc", 0.5, None, 0), "troll": ("troll", 0.55, None, 0), "zombie": ("zombie", 0.52, None, 0),
            "ghost": ("ghost", 1.0, None, 0), "golem": ("golem", 0.62, None, 0), "knight": ("dullahan", 0.58, None, 0)}


def _crop(me, keep):
    low = min(v.co.z for v in me.vertices)
    high = max(v.co.z for v in me.vertices)
    cut = high - (high - low) * keep
    bm = bmesh.new()
    bm.from_mesh(me)
    result = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, cut),
                                    plane_no=(0, 0, 1), clear_inner=True)
    bmesh.ops.holes_fill(bm, edges=[e for e in result["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
    bm.to_mesh(me)
    bm.free()


def monster(uid):
    rig, keep, action, frame = MONSTERS[uid]
    stage = bpy.context.scene
    bpy.context.window.scene = bpy.data.scenes[stage["previous"]]
    ob = studio.posed(f"EN_{rig}", f"EN_{rig}_Mesh", action and f"EN_{rig}_{action}", frame, k.collection())
    bpy.context.window.scene = stage
    if keep < 1:
        _crop(ob.data, keep)


ICONS = {uid: (lambda uid=uid: monster(uid)) for uid in MONSTERS}
