"""The boss. Modelled at goblin scale (design units) and enlarged by K; bone names and rest pose are fixed."""
import bmesh

import goblin_king_body
import goblin_king_head
import goblin_king_limbs
import lib
import paint
import sculpt

K = 2.4


def materials():
    m = lib.make_mat
    return dict(
        skin=m("GB_Skin", 0x6cc04a), skin2=m("GB_SkinDark", 0x559c3c), belly=m("GK_Belly", 0x8fd468, 0.8),
        gold=m("GK_Gold", 0xf2b84b, 0.35), gem=m("GK_Gem", 0xe8506b, 0.3, emit=1.5),
        cape=m("GK_Cape", 0xb8304a), cape2=m("GK_CapeInner", 0x6a2a6e), fur=m("GK_Fur", 0xe8dcc0, 0.95),
        eye=m("GK_Eye", 0xff5a6e, 0.4, emit=2.0), dark=m("GB_Dark", 0x241a2c), tooth=m("GB_Tooth", 0xfff1d6, 0.6),
        sclera=m("GK_Sclera", 0xffe9a0, 0.5), shine=m("GK_Shine", 0xffffff, 0.3, emit=1.0),
        wood=m("GB_Wood", 0x7a4a3a), belt=m("GB_Belt", 0x4a3226, 0.7), metal=m("GB_Metal", 0x9ea1b4, 0.4),
        ear=m("GB_EarInner", 0xd9707a),
    )


def unit_spec():
    spec = [
        ("root", (0, 0, 0), (0, 0.125, 0), None),
        ("hips", (0, 0, 0.42), (0, 0, 0.6), "root"),
        ("spine", (0, 0, 0.6), (0, 0, 0.98), "hips"),
        ("head", (0, -0.05, 1.02), (0, -0.05, 1.6), "spine"),
        ("jaw", (0, 0, 1.1), (0, -0.3, 1.06), "head"),
        ("cape", (0, 0.3, 1.0), (0, 0.36, 0.3), "spine"),
    ]
    for s, n in ((1, "L"), (-1, "R")):
        spec += [
            (f"ear.{n}", (s * 0.3, -0.02, 1.28), (s * 0.62, 0.04, 1.2), "head"),
            (f"upperarm.{n}", (s * 0.42, -0.02, 0.94), (s * 0.52, -0.02, 0.68), "spine"),
            (f"forearm.{n}", (s * 0.52, -0.02, 0.68), (s * 0.55, -0.08, 0.44), f"upperarm.{n}"),
            (f"hand.{n}", (s * 0.55, -0.08, 0.44), (s * 0.56, -0.1, 0.32), f"forearm.{n}"),
            (f"thigh.{n}", (s * 0.18, 0, 0.42), (s * 0.2, 0, 0.22), "hips"),
            (f"shin.{n}", (s * 0.2, 0, 0.22), (s * 0.2, 0.02, 0.07), f"thigh.{n}"),
            (f"foot.{n}", (s * 0.2, 0.02, 0.07), (s * 0.2, -0.2, 0.03), f"shin.{n}"),
        ]
    return spec


def bone_spec():
    return [(name, tuple(c * K for c in head), tuple(c * K for c in tail), parent)
            for name, head, tail, parent in unit_spec()]


def build(coll_name="GoblinKing"):
    coll = lib.get_coll(coll_name, clear=True)
    M = materials()
    spec = bone_spec()
    S = sculpt.Sculptor([b[0] for b in spec], list(M.values()))
    goblin_king_body.build(S, M)
    goblin_king_head.build(S, M)
    goblin_king_limbs.build(S, M, unit_spec())
    bmesh.ops.scale(S.bm, vec=(K, K, K), verts=S.bm.verts)
    mesh = S.to_object("GoblinKing_Mesh", coll)
    arm = lib.make_armature("GoblinKing", spec, coll)
    paint.paint(mesh)
    lib.bind(mesh, arm)
    return arm, mesh
