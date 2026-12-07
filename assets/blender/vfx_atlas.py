"""Renders the effect flipbooks with Blender shader nodes into fx_atlas.webp.

8 x 8 grid, one 16-frame sequence per two rows. Red = glow intensity, green = white-hot core."""
import math
import os
import tempfile

import bpy
import numpy as np

CELL, GRID, FRAMES = 128, 8, 16
SEQUENCES = ("blast", "zap", "puff", "flare")


class Graph:
    """Small wrapper so node math reads like math."""

    def __init__(self, tree):
        self.tree = tree

    def node(self, kind, **props):
        n = self.tree.nodes.new(kind)
        for key, value in props.items():
            setattr(n, key, value)
        return n

    def link(self, value, socket):
        if isinstance(value, (int, float)):
            socket.default_value = value
        else:
            self.tree.links.new(value, socket)

    def math(self, op, a, b=0.0, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.link(a, n.inputs[0])
        self.link(b, n.inputs[1])
        return n.outputs[0]

    def add(self, a, b):
        return self.math("ADD", a, b)

    def sub(self, a, b):
        return self.math("SUBTRACT", a, b)

    def mul(self, a, b):
        return self.math("MULTIPLY", a, b)

    def smooth(self, lo, hi, x):
        """0 below lo, 1 above hi, smooth between; lo > hi inverts it."""
        t = self.math("DIVIDE", self.sub(x, lo), self.sub(hi, lo), clamp=True)
        return self.mul(self.mul(t, t), self.sub(3.0, self.mul(2.0, t)))

    def noise(self, vector, scale, w, detail=3.0):
        n = self.node("ShaderNodeTexNoise", noise_dimensions="4D")
        self.link(vector, n.inputs["Vector"])
        self.link(scale, n.inputs["Scale"])
        self.link(w, n.inputs["W"])
        self.link(detail, n.inputs["Detail"])
        return n.outputs[0]

    def coords(self):
        """(position in -1..1, radius, angle) across the plane."""
        uv = self.node("ShaderNodeTexCoord").outputs["Object"]
        sep = self.node("ShaderNodeSeparateXYZ")
        self.link(uv, sep.inputs[0])
        x, y = sep.outputs[0], sep.outputs[1]
        r = self.math("SQRT", self.add(self.mul(x, x), self.mul(y, y)))
        return uv, r, self.math("ARCTAN2", y, x)


def blast(g, t):
    p, r, _ = g.coords()
    n = g.noise(p, 2.6, t * 1.3, 4.0)
    radius = 0.28 + 0.62 * (1 - (1 - t) ** 3)
    d = g.add(g.math("DIVIDE", r, radius), g.mul(g.sub(n, 0.5), 1.7))
    body = g.smooth(1.05, 0.65, d)
    holes = g.smooth(0.28 + t * 0.4, 0.42 + t * 0.4, g.noise(p, 4.5, t * 2.0 + 7.0))
    inten = g.mul(g.mul(body, g.add(g.mul(holes, t), 1 - t)), (1 - t) ** 0.35)
    core = g.mul(g.smooth(0.85, 0.15, d), max(0.0, 1 - t * 1.8))
    return inten, core


def zap(g, t):
    p, r, _ = g.coords()
    seed = math.floor(t * FRAMES) * 3.17
    ridge = lambda scale, off: g.math("ABSOLUTE", g.sub(g.noise(p, scale, seed + off, 2.0), 0.5))
    lines = g.math("MAXIMUM", g.smooth(0.035, 0.004, ridge(1.7, 0.0)), g.smooth(0.028, 0.004, ridge(2.9, 11.0)))
    reach = 0.5 + 0.45 * math.sin(math.pi * min(1.0, t * 1.4 + 0.15))
    mask = g.smooth(reach, reach * 0.35, r)
    glow = g.mul(g.smooth(0.5, 0.0, r), 0.5)
    inten = g.mul(g.math("MAXIMUM", g.mul(lines, mask), glow), (1 - t) ** 0.6)
    core = g.mul(g.mul(lines, g.smooth(reach * 0.7, 0.0, r)), 1 - t)
    return inten, core


def puff(g, t):
    p, r, _ = g.coords()
    n = g.noise(p, 2.2, t * 0.8 + 19.0, 3.0)
    radius = 0.4 + 0.5 * math.sqrt(t)
    d = g.add(g.math("DIVIDE", r, radius), g.mul(g.sub(n, 0.5), 2.1))
    body = g.smooth(1.0, 0.35, d)
    holes = g.smooth(0.2 + t * 0.45, 0.45 + t * 0.4, g.noise(p, 3.6, t + 31.0))
    inten = g.mul(g.mul(body, holes), (1 - t) ** 0.5)
    return inten, g.mul(g.smooth(0.6, 0.0, d), 0.3 * (1 - t))


def flare(g, t):
    _, r, a = g.coords()
    spoke = lambda count, phase, power: g.math("POWER", g.math("ABSOLUTE", g.math("COSINE", g.add(g.mul(a, count / 2), phase))), power)
    spikes = g.math("MAXIMUM", spoke(4, 0.0, 60.0), g.mul(spoke(10, 0.6, 30.0), 0.55))
    reach = 0.95 * (1 - (1 - min(1.0, t * 2.2)) ** 3)
    star = g.mul(spikes, g.smooth(max(0.05, reach), 0.0, r))
    ring_at = 0.12 + 0.75 * (1 - (1 - t) ** 2)
    ring = g.smooth(0.09 * (1 - t) + 0.02, 0.0, g.math("ABSOLUTE", g.sub(r, ring_at)))
    glow = g.smooth(0.42 * (1 - t) + 0.02, 0.0, r)
    inten = g.mul(g.math("MAXIMUM", g.math("MAXIMUM", star, glow), g.mul(ring, 0.45)), (1 - t) ** 0.4)
    return inten, g.mul(glow, 1 - t)


BUILD = {"blast": blast, "zap": zap, "puff": puff, "flare": flare}


def material(name, t):
    m = bpy.data.materials.new("fx_flip")
    m.use_nodes = True
    tree = m.node_tree
    tree.nodes.clear()
    g = Graph(tree)
    inten, core = BUILD[name](g, t)
    _, r, _ = g.coords()
    edge = g.smooth(1.0, 0.9, r)
    rgb = g.node("ShaderNodeCombineColor")
    g.link(g.mul(inten, edge), rgb.inputs[0])
    g.link(g.mul(core, edge), rgb.inputs[1])
    emit = g.node("ShaderNodeEmission")
    g.link(rgb.outputs[0], emit.inputs["Color"])
    out = g.node("ShaderNodeOutputMaterial")
    g.link(emit.outputs[0], out.inputs["Surface"])
    return m


def make_scene():
    scene = bpy.data.scenes.new("fx_atlas")
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = scene.render.resolution_y = CELL
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Raw"
    scene.eevee.taa_render_samples = 16
    world = bpy.data.worlds.new("fx_black")
    world.use_nodes = True
    next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0, 0, 0, 1)
    scene.world = world
    cam = bpy.data.cameras.new("fx_cam")
    cam.type, cam.ortho_scale = "ORTHO", 2.0
    cam_ob = bpy.data.objects.new("fx_cam", cam)
    cam_ob.location = (0, 0, 5)
    scene.collection.objects.link(cam_ob)
    scene.camera = cam_ob
    mesh = bpy.data.meshes.new("fx_plane")
    mesh.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
    plane = bpy.data.objects.new("fx_plane", mesh)
    scene.collection.objects.link(plane)
    return scene, plane, (cam, cam_ob, mesh, plane, world)


def render_cell(scene, plane, name, frame, path):
    mat = material(name, frame / FRAMES)
    plane.data.materials.clear()
    plane.data.materials.append(mat)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True, scene=scene.name)
    bpy.data.materials.remove(mat)
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = "Non-Color"
    px = np.empty(CELL * CELL * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(CELL, CELL, 4)


def save(atlas, out_path):
    size = CELL * GRID
    img = bpy.data.images.new("fx_atlas", size, size, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(atlas.ravel())
    img.filepath_raw = out_path
    img.file_format = "WEBP"
    img.save(quality=100)
    bpy.data.images.remove(img)


def build(out_path):
    scene, plane, parts = make_scene()
    atlas = np.zeros((CELL * GRID, CELL * GRID, 4), np.float32)
    atlas[..., 3] = 1
    tmp = os.path.join(tempfile.gettempdir(), "skullbonk_fx_cell.png")
    for s, name in enumerate(SEQUENCES):
        for f in range(FRAMES):
            index = s * FRAMES + f
            col, row = index % GRID, index // GRID
            y = (GRID - 1 - row) * CELL
            atlas[y:y + CELL, col * CELL:(col + 1) * CELL] = render_cell(scene, plane, name, f, tmp)
    save(atlas, out_path)
    os.remove(tmp)
    cam, cam_ob, mesh, plane, world = parts
    bpy.data.scenes.remove(scene)
    for ob in (cam_ob, plane):
        bpy.data.objects.remove(ob)
    bpy.data.cameras.remove(cam)
    bpy.data.meshes.remove(mesh)
    bpy.data.worlds.remove(world)
    return out_path
