"""Model checks across the rest pose and every animation frame.

check() finds pieces that have come away from the rest; pierce() finds weapons sunk into the body."""
import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree


def posed(arm, mesh, clips, step=1, rest=True):
    """Yields (label, vertex positions) per pose. clips: {action name: frame count}."""
    for c in mesh.users_collection:
        c.hide_viewport = False
    tracks = list(arm.animation_data.nla_tracks) if arm.animation_data else []
    muted = [t.mute for t in tracks]
    for t in tracks:
        t.mute = True
    poses = [(None, 0)] if rest else []
    poses += [(name, f) for name, count in clips.items() for f in range(0, count, step)]
    for action, frame in poses:
        arm.data.pose_position = "POSE" if action else "REST"
        for bone in arm.pose.bones:
            bone.matrix_basis = Matrix()
        if arm.animation_data:
            arm.animation_data.action = bpy.data.actions[action] if action else None
        bpy.context.scene.frame_set(frame)
        ev = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
        em = ev.to_mesh()
        coords = [v.co.copy() for v in em.vertices]
        ev.to_mesh_clear()
        yield f"{action or 'rest'}:{frame}", coords
    if arm.animation_data:
        arm.animation_data.action = None
    arm.data.pose_position = "POSE"
    for t, m in zip(tracks, muted):
        t.mute = m


def islands(me):
    parent = list(range(len(me.vertices)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for e in me.edges:
        a, b = (root(i) for i in e.vertices)
        parent[a] = b
    groups = {}
    for p in me.polygons:
        groups.setdefault(root(p.vertices[0]), []).append(list(p.vertices))
    return list(groups.values())


def _touching(a, b, tolerance):
    (tree_a, pts_a, lo_a, hi_a), (tree_b, pts_b, lo_b, hi_b) = a, b
    if any(lo_a[i] > hi_b[i] + tolerance or lo_b[i] > hi_a[i] + tolerance for i in range(3)):
        return False
    if tree_a.overlap(tree_b):
        return True
    return any(tree_b.find_nearest(p, tolerance)[0] for p in pts_a) or any(tree_a.find_nearest(p, tolerance)[0] for p in pts_b)


def detached(coords, groups, tolerance):
    """Returns the groups of islands that do not reach the biggest one, as (island count, centre) pairs."""
    shapes = []
    for polys in groups:
        used = sorted({i for loop in polys for i in loop})
        index = {v: n for n, v in enumerate(used)}
        pts = [coords[i] for i in used]
        tree = BVHTree.FromPolygons(pts, [[index[i] for i in loop] for loop in polys])
        lo = [min(p[k] for p in pts) for k in range(3)]
        hi = [max(p[k] for p in pts) for k in range(3)]
        shapes.append((tree, pts, lo, hi))
    left, clusters = set(range(len(shapes))), []
    while left:
        stack, cluster = [left.pop()], []
        while stack:
            i = stack.pop()
            cluster.append(i)
            near = [j for j in left if _touching(shapes[i], shapes[j], tolerance)]
            left.difference_update(near)
            stack += near
        clusters.append(cluster)
    clusters.sort(key=lambda c: -sum(len(shapes[i][1]) for i in c))
    out = []
    for c in clusters[1:]:
        pts = [p for i in c for p in shapes[i][1]]
        centre = tuple(round(sum(p[k] for p in pts) / len(pts), 2) for k in range(3))
        out.append((len(c), centre))
    return out


def check(arm, mesh, clips, tolerance, step=1):
    """Returns {pose label: detached pieces} for the poses with problems."""
    groups = islands(mesh.data)
    problems = {}
    for label, coords in posed(arm, mesh, clips, step):
        loose = detached(coords, groups, tolerance)
        if loose:
            problems[label] = loose
    return problems


def hands_in_head(arm, mesh, clips):
    """Returns {pose label: crossing face pairs} between forearms or hands and the head."""
    names = {g.index: g.name for g in mesh.vertex_groups}
    main = [names[max(v.groups, key=lambda g: g.weight).group] for v in mesh.data.vertices]
    faces = [list(p.vertices) for p in mesh.data.polygons]
    limbs = [f for f in faces if all(main[i].split(".")[0] in ("forearm", "hand") for i in f)]
    head = [f for f in faces if all(main[i].split(".")[0] in ("head", "jaw", "ear") for i in f)]
    hits = {}
    if limbs and head:
        for label, coords in posed(arm, mesh, clips, rest=False):
            crossing = BVHTree.FromPolygons(coords, limbs).overlap(BVHTree.FromPolygons(coords, head))
            if crossing:
                hits[label] = len(crossing)
    return hits


def pierce(arm, mesh, clips, holding=("forearm.R", "upperarm.R")):
    """Returns {pose label: crossing face pairs} between the weapon and everything but the arm that holds it."""
    held = set(mesh.get("held", []))
    arm_groups = {g.index for g in mesh.vertex_groups if g.name in holding}
    own = {v.index for v in mesh.data.vertices if any(g.group in arm_groups and g.weight > 0 for g in v.groups)}
    faces = [list(p.vertices) for p in mesh.data.polygons]
    weapon = [f for f in faces if f[0] in held]
    body = [f for f in faces if not any(i in held or i in own for i in f)]
    hits = {}
    for label, coords in posed(arm, mesh, clips, rest=False):
        crossing = BVHTree.FromPolygons(coords, weapon).overlap(BVHTree.FromPolygons(coords, body))
        if crossing:
            hits[label] = len(crossing)
    return hits
