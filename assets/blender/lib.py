import bpy
import numpy as np
from mathutils import Matrix


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


LOW_POLY = True
PASTEL = 0.0 if LOW_POLY else 0.08


def pastel(c):
    return c + (1 - c) * PASTEL


def hexcol(h):
    return tuple(srgb_to_linear(pastel(((h >> s) & 255) / 255)) for s in (16, 8, 0)) + (1.0,)


def principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def make_mat(name, hexc, rough=0.85, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = principled(m)
    col = hexcol(hexc)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0:
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = col
    return m


def palette_mat(name, emissive=False):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = principled(m)
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Color"
    nt.links.new(ca.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    if emissive:
        nt.links.new(ca.outputs[0], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 2.0
    return m


def get_coll(name, clear=False):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    if clear:
        c.hide_viewport = False
        c.hide_render = False
        for o in list(c.objects):
            data = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if isinstance(data, bpy.types.Mesh) and data.users == 0:
                bpy.data.meshes.remove(data)
            elif isinstance(data, bpy.types.Armature) and data.users == 0:
                bpy.data.armatures.remove(data)
    return c


def hide_coll(name, hidden=True):
    c = bpy.data.collections.get(name)
    if c:
        c.hide_viewport = hidden
        c.hide_render = hidden


def make_armature(name, spec, coll):
    """spec: list of (bone, head, tail, parent)."""
    arm = bpy.data.armatures.new(name)
    ob = bpy.data.objects.new(name, arm)
    coll.objects.link(ob)
    view = bpy.context.view_layer
    view.objects.active = ob
    for o in view.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for bn, h, t, p in spec:
        eb = arm.edit_bones.new(bn)
        eb.head, eb.tail, eb.roll = h, t, 0
        if p:
            eb.parent = arm.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ob.pose.bones:
        pb.rotation_mode = 'XYZ'
    return ob


def bind(mesh_ob, arm_ob):
    mesh_ob.parent = arm_ob
    mod = mesh_ob.modifiers.new("Armature", 'ARMATURE')
    mod.object = arm_ob


def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)


def animate(arm, name, keys, loop=True, loc_bones=("hips", "root")):
    """keys: {frame: {bone: {'r': euler, 'l': location, 's': scale}}}; bones missing at a frame are keyed at rest."""
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    if arm.animation_data is None:
        arm.animation_data_create()
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data.action = act
    used, scaled = set(), set()
    for d in keys.values():
        used |= set(d)
        scaled |= {bn for bn, v in d.items() if 's' in v}
    for fr, d in sorted(keys.items()):
        for bn in used:
            pb = arm.pose.bones[bn]
            v = d.get(bn, {})
            pb.rotation_euler = v.get('r', (0, 0, 0))
            pb.location = v.get('l', (0, 0, 0))
            pb.keyframe_insert("rotation_euler", frame=fr, group=bn)
            if bn in loc_bones:
                pb.keyframe_insert("location", frame=fr, group=bn)
            if bn in scaled:
                pb.scale = v.get('s', (1, 1, 1))
                pb.keyframe_insert("scale", frame=fr, group=bn)
    frames = sorted(keys)
    act.frame_range = (frames[0], frames[-1])
    act.use_frame_range = True
    act.use_cyclic = loop
    arm.animation_data.action = None
    reset_pose(arm)
    return act


def raised(flex, out):
    """Upper arm lifted sideways by 'out' first, then swung by 'flex', so it circles wide of a big head."""
    turn = Matrix.Rotation(flex, 3, 'X') @ Matrix.Rotation(out, 3, 'Z')
    return {'r': tuple(turn.to_euler('XYZ'))}


def mirror(d):
    out = {}
    for bn, v in d.items():
        if bn.endswith(".L"):
            nb = bn[:-2] + ".R"
        elif bn.endswith(".R"):
            nb = bn[:-2] + ".L"
        else:
            nb = bn
        r = v.get('r', (0, 0, 0))
        out[nb] = dict(v, r=(r[0], -r[1], -r[2]))
    return out


def push_nla(arm, actions, prefix_len=3):
    """One NLA track per action so the glTF exporter writes them as separate clips."""
    ad = arm.animation_data
    ad.action = None
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    for a in actions:
        act = bpy.data.actions[a]
        tr = ad.nla_tracks.new()
        tr.name = a[prefix_len:]
        tr.strips.new(tr.name, int(act.frame_range[0]), act)


def merge_mesh_instances(name, items, coll):
    """Bake many transformed copies of meshes into one mesh without bpy.ops.
    items: list of (mesh, Matrix). Material slots are unified by material."""
    cos, loops, starts, totals, mats, cols = [], [], [], [], [], []
    v_off = l_off = 0
    materials = []
    for me, _ in items:
        for m in me.materials:
            if m not in materials:
                materials.append(m)
    for me, mtx in items:
        nv, nl, npoly = len(me.vertices), len(me.loops), len(me.polygons)
        co = np.empty(nv * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        m = np.array(mtx, np.float32)
        cos.append(co @ m[:3, :3].T + m[:3, 3])
        vi = np.empty(nl, np.int32)
        me.loops.foreach_get("vertex_index", vi)
        loops.append(vi + v_off)
        st = np.empty(npoly, np.int32)
        me.polygons.foreach_get("loop_start", st)
        starts.append(st + l_off)
        tt = np.empty(npoly, np.int32)
        me.polygons.foreach_get("loop_total", tt)
        totals.append(tt)
        mi = np.empty(npoly, np.int32)
        me.polygons.foreach_get("material_index", mi)
        remap = np.array([materials.index(m) for m in me.materials], np.int32)
        mats.append(remap[mi])
        c = np.empty(nl * 4, np.float32)
        me.color_attributes["Color"].data.foreach_get("color", c)
        cols.append(c)
        v_off += nv
        l_off += nl
    out = bpy.data.meshes.new(name)
    allco = np.concatenate(cos)
    out.vertices.add(len(allco))
    out.vertices.foreach_set("co", allco.ravel())
    allloops = np.concatenate(loops)
    out.loops.add(len(allloops))
    out.loops.foreach_set("vertex_index", allloops)
    allst = np.concatenate(starts)
    out.polygons.add(len(allst))
    out.polygons.foreach_set("loop_start", allst)
    out.polygons.foreach_set("loop_total", np.concatenate(totals))
    out.polygons.foreach_set("material_index", np.concatenate(mats))
    out.update(calc_edges=True)
    ca = out.color_attributes.new("Color", 'FLOAT_COLOR', 'CORNER')
    ca.data.foreach_set("color", np.concatenate(cols))
    for m in materials:
        out.materials.append(m)
    out.polygons.foreach_set("use_smooth", np.full(len(allst), not LOW_POLY, bool))
    ob = bpy.data.objects.new(name, out)
    coll.objects.link(ob)
    return ob


def export_glb(objs, path, **kw):
    view = bpy.context.view_layer
    unhidden = []
    for o in view.objects:
        o.select_set(False)
    for o in objs:
        for c in o.users_collection:
            if c.hide_viewport:
                c.hide_viewport = False
                unhidden.append(c)
        o.hide_viewport = False
        o.hide_set(False)
        o.select_set(True)
    view.objects.active = objs[0]
    args = dict(filepath=path, export_format='GLB', use_selection=True, export_lights=False,
                export_cameras=False, export_vertex_color='MATERIAL', export_yup=True, export_normals=not LOW_POLY)
    args.update(kw)
    result = bpy.ops.export_scene.gltf(**args)
    for c in unhidden:
        c.hide_viewport = True
    return result


def glb_json(path):
    import json
    import struct
    data = open(path, "rb").read()
    n = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20:20 + n])
