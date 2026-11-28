"""Clean set inside the Manhattan model: hero tower, plaza, street edges and three simple neighbours that hide the cut."""
import os
import math
import random
import sys
import importlib
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import city as CT
import world as W
for m in (C, CT, W):
    importlib.reload(m)


def build():
    C.clear_collection("Set")
    s = C.col("Set")
    M = W.mats()
    W.hero(M, C.col("Hero", s))
    g = C.col("Ground", s)
    # plaza slab over the cleared block, sidewalks along the edges, asphalt beyond to cover the jagged cut
    C.box("asphalt_patch", (330, 250, .1), (0, 60, -.03), g, M["asphalt"])
    C.box("block_paving", (262, 190, .16), (0, 56, .05), g, M["paving"])
    C.box("plaza_front", (120, 34, .17), (0, -17, .055), g, M["plaza"])
    for nm, size, loc in (("curb_front", (262, .3, .2), (0, -39.0, .04)),
                          ("curb_left", (.3, 190, .2), (-131, 56, .04)),
                          ("curb_right", (.3, 190, .2), (131, 56, .04))):
        C.box(nm, size, loc, g, M["curb"])
    for k in range(-14, 15):
        C.box(f"lane_dash_{k}", (3.0, .15, .02), (k * 11.0, -52.0, .0), g, M["paint"])
    for k in range(9):
        C.box(f"zebra_{k}", (.7, 9.0, .02), (-36 + k * 1.4 - 4, -48.0, .0), g, M["paint"])
    # neighbours on the same block (simple, clean)
    n = C.col("Neighbours", s)
    st = CT.STYLES
    for nm, size, loc, mat, r in (("nb_left", (66, 120, 96), (-97, 88, 48), st[0], 4),
                                  ("nb_left_low", (66, 50, 28), (-97, -1, 14), st[4], 3),
                                  ("nb_right", (66, 150, 128), (97, 73, 64), st[1], 6),
                                  ("nb_back", (110, 70, 52), (0, 115, 26), st[5], 4)):
        o = C.box(nm, size, loc, n, mat)
        W.rounded(o, r, 5)
    # planters and benches on the plaza (the pen lands on the bench at BENCH_X)
    wood = C.pmat("bench_wood", C.srgb("#8a5a36"), rough=.55)
    steel = C.pmat("bench_steel", C.srgb("#3a3d42"), rough=.4, metal=.9)
    planter = CT.concrete_mat("planter_stone", C.srgb("#cfc8bb"), rough=.6, scale=3)
    soil = C.pmat("planter_soil", C.srgb("#3d2c1f"), rough=.95)
    p = C.col("Props", s)
    for i, x in enumerate((-36.0, -12.0, 12.0, 36.0)):
        C.box(f"planter_{i}", (5.0, 5.0, .7), (x, -24.0, .4), p, planter, bevel=.04)
        C.box(f"planter_soil_{i}", (4.5, 4.5, .1), (x, -24.0, .72), p, soil)
    print("set built")


if __name__ == "__main__":
    build()
