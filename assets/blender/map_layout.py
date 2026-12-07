"""Decides where every prop goes. Items are (prop, x, z, rotY, scale) in game coordinates.

rotY follows three.js: the prop's front (Blender -Y, glTF +Z) points along (sin rotY, cos rotY),
and its local X axis along (cos rotY, -sin rotY).
"""
import math
import random

from map_terrain import HALF, ROADS, WATER, ground, region_at

# Collision circles (local x, local z, r) at scale 1. Props missing here are walk-through.
SHAPES = {
    "tree_round": [(0, 0, 0.6)], "tree_pine": [(0, 0, 0.5)], "tree_dead": [(0, 0, 0.4)],
    "rock_big": [(0, 0, 1.3)], "rock_small": [(0, 0, 0.6)], "pillar_broken": [(0, 0, 0.8)],
    "goblin_tent": [(0, 0, 1.5)], "goblin_totem": [(0, 0, 0.5)], "campfire": [(0, 0, 0.9)],
    "grave_cross": [(0, 0, 0.35)], "grave_stone": [(0, 0, 0.4)], "crystal": [(0, 0, 0.7)],
    "castle_wall": [(x, 0, 0.95) for x in (-2.25, -0.75, 0.75, 2.25)],
    "castle_tower": [(0, 0, 2.1)], "castle_gate": [(-2.9, 0, 1.2), (2.9, 0, 1.2)],
    "castle_keep": [(x, z, 1.35) for x in (-3.4, -1.2, 1.2, 3.4) for z in (-3.4, -1.2, 1.2, 3.4)],
    "house_a": [(-1.1, 0, 1.6), (1.1, 0, 1.6)], "house_b": [(0, 0, 1.8)], "market_stall": [(0, 0, 1.3)],
    "well": [(0, 0, 1.1)], "banner": [(0, 0, 0.3)], "lantern": [(0, 0, 0.25)],
    "giant_mushroom": [(0, 0, 0.7)], "glow_mushroom": [(0, 0, 0.5)], "crystal_blue": [(0, 0, 0.7)],
    "menhir": [(0, 0, 0.6)],
    "chapel_ruin": [(x, -y, 0.85) for x, y in ((-2.9, -3.3), (-2.9, -1.2), (-2.9, 1.6), (2.9, -3.0), (2.9, 0.8), (2.9, 3.4))]
    + [(x, -4.4, 0.8) for x in (-2.4, -0.8, 0.8, 2.4)] + [(-1.9, 4.5, 0.9), (2.3, 4.5, 0.7)],
    "palisade": [(x, 0, 0.45) for x in (-2.1, -0.7, 0.7, 2.1)],
    "watchtower": [(0, 0, 1.7)], "rock_arch": [(-2.8, 0, 1.3), (2.8, 0, 1.3)], "rock_spire": [(0, 0, 1.3)],
}
# Footprint radius used to keep props apart while placing them.
SPACING = {"bush": 0.8, "mushrooms": 0.5, "bone_pile": 0.6, "reeds": 0.5, "castle_keep": 7.0, "chapel_ruin": 5.5,
           "house_a": 2.9, "house_b": 2.5, "market_stall": 2.0, "castle_wall": 3.0, "castle_gate": 4.0,
           "castle_tower": 2.3, "palisade": 2.8, "watchtower": 2.2, "rock_arch": 3.8}
SHAPES.update({
    "fence": [(x, 0, 0.25) for x in (-1.8, -0.6, 0.6, 1.8)], "barrel": [(0, 0, 0.45)], "crate_stack": [(0, 0, 0.8)],
    "log_pile": [(0, 0, 1.1)], "stump": [(0, 0, 0.5)], "haystack": [(0, 0, 1.1)], "signpost": [(0, 0, 0.25)],
    "cart": [(0, 0, 1.1)], "boulder": [(0, 0, 1.7)], "boulder_warm": [(0, 0, 1.6)], "cabin": [(-1.2, 0, 1.7), (1.2, 0, 1.7)],
    "house_tall": [(0, 0, 1.8)], "mesa_rock": [(0, 0, 1.4)], "rock_slab": [(-0.6, 0, 0.9), (0.6, 0, 0.9), (1.3, 0.5, 0.7)],
    "thorn_bush": [(0, 0, 0.5)],
})
SPACING.update({"cabin": 3.2, "house_tall": 2.6, "fence": 0.5, "boulder": 1.9, "boulder_warm": 1.8, "log_pile": 1.2,
                "stepping_stones": 2.0, "lily_pads": 0.7, "mesa_rock": 2.6, "rock_slab": 2.0, "thorn_bush": 0.9})
SHAPES.update({
    "fountain": [(0, 0, 2.3)], "lamp_post": [(0, 0, 0.3)], "bench": [(-0.6, 0, 0.45), (0.6, 0, 0.45)],
    "notice_board": [(-0.8, 0, 0.3), (0.8, 0, 0.3)], "statue_knight": [(0, 0, 0.95)], "flower_bed": [(0, 0, 1.1)],
    "bunting": [(-3, 0, 0.3), (3, 0, 0.3)], "windmill": [(0, 0, 2.3)], "elven_arch": [(-2.9, 0, 0.45), (2.9, 0, 0.45)],
    "witch_hut": [(0, 0, 2.0)], "mine_entrance": [(0, 0.6, 1.7), (-2.1, 0.2, 1.1), (2.1, 0.2, 1.1)], "rune_stone": [(0, 0, 0.6)],
})
SPACING.update({"fountain": 3.0, "windmill": 3.0, "witch_hut": 2.8, "mine_entrance": 3.4, "statue_knight": 1.3, "flower_bed": 1.2,
                "bench": 1.0, "notice_board": 1.1, "rune_stone": 0.9, "elven_arch": 3.6, "bunting": 3.4, "lamp_post": 0.4})
VARIANTS = {
    "house_a": ("house_blue", "house_yellow", "house_red", "house_teal"),
    "tree_round": ("tree_round_b", "tree_round_c", "tree_round_d"),
    "tree_pine": ("tree_pine_tall", "tree_pine_snow"),
    "bush": ("bush_flower", "bush_dry"),
}
BASE_OF = {v: base for base, names in VARIANTS.items() for v in names}
for _v, _base in BASE_OF.items():
    if _base in SHAPES:
        SHAPES[_v] = SHAPES[_base]
    if _base in SPACING:
        SPACING[_v] = SPACING[_base]
SHAPES["tree_pine_tall"] = [(0, 0, 0.5)]
CELL = 6
LIMIT = HALF - 10


def spacing(name):
    if name in SPACING:
        return SPACING[name]
    return max(r + math.hypot(x, z) for x, z, r in SHAPES.get(name, [(0, 0, 0.5)]))


def world_circles(name, x, z, rot, s):
    c, sn = math.cos(rot), math.sin(rot)
    return [(x + (lx * c + lz * sn) * s, z + (-lx * sn + lz * c) * s, r * s) for lx, lz, r in SHAPES.get(name, [])]


def facing(x, z, tx, tz):
    return math.atan2(tx - x, tz - z)


def along(dx, dz):
    """rotY that lays a prop's local X axis along the direction (dx, dz)."""
    return math.atan2(-dz, dx)


class Layout:
    def __init__(self, h, pathmask, seed=7):
        self.h, self.pathmask = h, pathmask
        self.rnd = random.Random(seed)
        self.items = []
        self.cells = {}
        self.reserved = []

    def reserve(self, x, z, r):
        self.reserved.append((x, z, r))

    def free(self, x, z, r):
        ci, cj = int(x // CELL), int(z // CELL)
        reach = int(r // CELL) + 2
        for i in range(ci - reach, ci + reach + 1):
            for j in range(cj - reach, cj + reach + 1):
                for p in self.cells.get((i, j), ()):
                    if math.hypot(x - p[1], z - p[2]) < r + spacing(p[0]) * p[4]:
                        return False
        return all(math.hypot(x - rx, z - rz) > r + rr for rx, rz, rr in self.reserved)

    def put(self, prop, x, z, rot=None, s=1.0, force=False):
        if abs(x) > LIMIT or abs(z) > LIMIT:
            return False
        if not force and not self.free(x, z, spacing(prop) * s):
            return False
        rot = self.rnd.random() * math.tau if rot is None else rot
        item = (prop, x, z, rot, s)
        self.items.append(item)
        self.cells.setdefault((int(x // CELL), int(z // CELL)), []).append(item)
        return True

    def ground(self, x, z):
        return ground(self.h, x, z)

    def slope(self, x, z):
        g = self.ground(x, z)
        return max(abs(self.ground(x + dx, z + dz) - g) for dx, dz in ((1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5)))

    def wet(self, x, z, margin=0.1):
        r = region_at(x, z)
        level = WATER["swamp"] if r == "swamp" else WATER["stream"] if r == "forest" else None
        return level is not None and self.ground(x, z) < level + margin

    def near_path(self, x, z, r=3):
        i, j = int(x + HALF), int(z + HALF)
        return self.pathmask[max(0, j - r):j + r + 1, max(0, i - r):i + r + 1].any()

    def open_ground(self, x, z, max_slope=1.2):
        return not self.near_path(x, z) and not self.wet(x, z) and self.slope(x, z) <= max_slope

    def scatter(self, region, table, count, bounds, max_slope=1.2, scale=(0.8, 1.25), tries_per=12):
        rnd, placed = self.rnd, 0
        names = [n for n, _ in table]
        weights = [w for _, w in table]
        (x0, x1), (z0, z1) = bounds
        for _ in range(count * tries_per):
            if placed >= count:
                break
            x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
            if region_at(x, z) != region or not self.open_ground(x, z, max_slope):
                continue
            placed += self.put(rnd.choices(names, weights)[0], x, z, s=rnd.uniform(*scale))
        return placed

    def along_roads(self, road_ids, step, fn):
        for ri in road_ids:
            pts = ROADS[ri]
            for (ax, az), (bx, bz) in zip(pts, pts[1:]):
                n = max(1, int(math.hypot(bx - ax, bz - az) / step))
                for k in range(n):
                    t = (k + 0.5) / n
                    x, z = ax + (bx - ax) * t, az + (bz - az) * t
                    fn(x, z, bx - ax, bz - az)


def place(h, pathmask):
    import map_regions
    L = Layout(h, pathmask)
    map_regions.place_all(L)
    return L
