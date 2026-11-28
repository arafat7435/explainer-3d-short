"""Procedural city: the 405 m hero tower (curtain wall with real mullions), the street in front of it and ~170 surrounding blocks."""
import os
import math
import random
import sys
import importlib
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
importlib.reload(C)

BAY, FLOOR = 1.5, 4.05          # curtain wall module of the hero tower
HX0, HX1, HY0, HY1 = -21.75, 21.75, 0.0, 43.5   # hero footprint
LOBBY = 8.1                      # double-height ground floor, recessed
RECESS = 1.6
PITCH, ZONE, WALK = 98.0, 70.0, 7.0


# ---------------- materials ----------------
def facade_mat(name, wall, glass, bay, floor_h, win_w=.62, win_b=.22, win_t=.82, ribbon=False, glass_rough=.06):
    """Object-space window grid on any box; roofs (faces pointing up) get the wall colour."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    t = C.NT(m)
    tc = t.n("ShaderNodeTexCoord")
    geo = t.n("ShaderNodeNewGeometry")
    sp = t.n("ShaderNodeSeparateXYZ")
    t.ln(tc.outputs["Object"], sp.inputs[0])
    sn = t.n("ShaderNodeSeparateXYZ")
    t.ln(geo.outputs["Normal"], sn.inputs[0])
    ax = t.math("ABSOLUTE", sn.outputs[0])
    ay = t.math("ABSOLUTE", sn.outputs[1])
    side_x = t.math("GREATER_THAN", ax, ay)                     # 1 on faces facing +-X
    u = t.n("ShaderNodeMix", data_type='FLOAT')
    t.ln(side_x, u.inputs[0])
    t.ln(sp.outputs[0], u.inputs[2])
    t.ln(sp.outputs[1], u.inputs[3])
    fu = t.math("FRACT", t.math("DIVIDE", u.outputs[0], bay))
    fv = t.math("FRACT", t.math("DIVIDE", sp.outputs[2], floor_h))
    m0 = (1 - win_w) / 2
    if ribbon:
        inside_u = t.math("ADD", 1.0, 0.0)
    else:
        inside_u = t.math("MULTIPLY", t.math("GREATER_THAN", fu, m0), t.math("LESS_THAN", fu, 1 - m0))
    inside_v = t.math("MULTIPLY", t.math("GREATER_THAN", fv, win_b), t.math("LESS_THAN", fv, win_t))
    win = t.math("MULTIPLY", inside_u, inside_v)
    az = t.math("ABSOLUTE", sn.outputs[2])
    win = t.math("MULTIPLY", win, t.math("LESS_THAN", az, .5))
    # gentle per-window variation so glass does not look like one flat sheet
    cell = t.n("ShaderNodeCombineXYZ")
    t.ln(t.math("FLOOR", t.math("DIVIDE", u.outputs[0], bay)), cell.inputs[0])
    t.ln(t.math("FLOOR", t.math("DIVIDE", sp.outputs[2], floor_h)), cell.inputs[1])
    wn = t.n("ShaderNodeTexWhiteNoise", noise_dimensions='3D')
    t.ln(cell.outputs[0], wn.inputs["Vector"])
    gl = t.mixc(t.math("MULTIPLY", wn.outputs["Value"], .55), glass, tuple(min(1, c * 1.9 + .01) for c in glass))
    # large soft dirt variation on walls
    noise = t.n("ShaderNodeTexNoise", in_Scale=.08, in_Detail=3.0)
    t.ln(tc.outputs["Object"], noise.inputs["Vector"])
    wallc = t.mixc(t.math("MULTIPLY", noise.outputs["Fac"], .35), wall, tuple(c * .8 for c in wall))
    base = t.mixc(win, wallc, gl)
    is_roof = t.math("GREATER_THAN", sn.outputs[2], .5)
    roofc = t.mixc(t.math("MULTIPLY", noise.outputs["Fac"], .6), C.srgb("#7d7c79"), C.srgb("#9a9893"))
    base = t.mixc(is_roof, base, roofc)
    rough = t.n("ShaderNodeMix", data_type='FLOAT')
    t.ln(win, rough.inputs[0])
    rough.inputs[2].default_value = .78
    rough.inputs[3].default_value = glass_rough
    b = t.n("ShaderNodeBsdfPrincipled")
    t.ln(base, b.inputs["Base Color"])
    t.ln(rough.outputs[0], b.inputs["Roughness"])
    out = t.n("ShaderNodeOutputMaterial")
    t.ln(b.outputs[0], out.inputs[0])
    return m


def curtain_glass():
    m = bpy.data.materials.get("hero_glass") or bpy.data.materials.new("hero_glass")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    t = C.NT(m)
    tc = t.n("ShaderNodeTexCoord")
    sp = t.n("ShaderNodeSeparateXYZ")
    t.ln(tc.outputs["Object"], sp.inputs[0])
    cell = t.n("ShaderNodeCombineXYZ")
    t.ln(t.math("FLOOR", t.math("DIVIDE", sp.outputs[0], BAY)), cell.inputs[0])
    t.ln(t.math("FLOOR", t.math("DIVIDE", sp.outputs[1], BAY)), cell.inputs[1])
    t.ln(t.math("FLOOR", t.math("DIVIDE", sp.outputs[2], FLOOR)), cell.inputs[2])
    wn = t.n("ShaderNodeTexWhiteNoise", noise_dimensions='3D')
    t.ln(cell.outputs[0], wn.inputs["Vector"])
    col = t.mixc(t.math("MULTIPLY", wn.outputs["Value"], .6), C.srgb("#16222e"), C.srgb("#2b3d4f"))
    rough = t.math("ADD", t.math("MULTIPLY", wn.outputs["Value"], .05), .015)
    b = t.n("ShaderNodeBsdfPrincipled")
    t.ln(col, b.inputs["Base Color"])
    t.ln(rough, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = .62
    out = t.n("ShaderNodeOutputMaterial")
    t.ln(b.outputs[0], out.inputs[0])
    return m


def concrete_mat(name, colour, tile=None, groove=None, rough=.82, scale=1.2):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    t = C.NT(m)
    tc = t.n("ShaderNodeTexCoord")
    noise = t.n("ShaderNodeTexNoise", in_Scale=scale, in_Detail=8.0, in_Roughness=.6)
    t.ln(tc.outputs["Object"], noise.inputs["Vector"])
    big = t.n("ShaderNodeTexNoise", in_Scale=.07, in_Detail=2.0)
    t.ln(tc.outputs["Object"], big.inputs["Vector"])
    v = t.math("ADD", t.math("MULTIPLY", noise.outputs["Fac"], .25), t.math("MULTIPLY", big.outputs["Fac"], .3))
    c = t.mixc(v, tuple(x * .82 for x in colour), tuple(min(1, x * 1.12) for x in colour))
    bump_h = noise.outputs["Fac"]
    if tile:
        sp = t.n("ShaderNodeSeparateXYZ")
        t.ln(tc.outputs["Object"], sp.inputs[0])
        gx = t.math("ABSOLUTE", t.math("SUBTRACT", t.math("FRACT", t.math("DIVIDE", sp.outputs[0], tile)), .5))
        gy = t.math("ABSOLUTE", t.math("SUBTRACT", t.math("FRACT", t.math("DIVIDE", sp.outputs[1], tile)), .5))
        edge = t.math("GREATER_THAN", t.math("MAXIMUM", gx, gy), .5 - groove / tile)
        c = t.mixc(t.math("MULTIPLY", edge, .55), c, tuple(x * .45 for x in colour))
        bump_h = t.math("SUBTRACT", t.math("MULTIPLY", noise.outputs["Fac"], .2), t.math("MULTIPLY", edge, .8))
    b = t.n("ShaderNodeBsdfPrincipled")
    t.ln(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bump = t.n("ShaderNodeBump", in_Strength=.35, in_Distance=.01)
    t.ln(bump_h, bump.inputs["Height"])
    t.ln(bump.outputs[0], b.inputs["Normal"])
    out = t.n("ShaderNodeOutputMaterial")
    t.ln(b.outputs[0], out.inputs[0])
    return m


def build():
    C.clear_collection("City")
    city = C.col("City")
    hero = C.col("HeroTower", city)
    street = C.col("Street", city)
    blocks = C.col("Blocks", city)

    glass = curtain_glass()
    alu = C.pmat("aluminium", C.srgb("#c7ccd1"), rough=.32, metal=.85)
    dark_alu = C.pmat("dark_aluminium", C.srgb("#2d3136"), rough=.35, metal=.8)
    stone = concrete_mat("stone_light", C.srgb("#d6d1c7"), rough=.7, scale=3)
    roofm = concrete_mat("roof_membrane", C.srgb("#9c9a95"), rough=.9, scale=2)
    walk = concrete_mat("sidewalk", C.srgb("#bdb9b1"), tile=1.5, groove=.012, scale=2.5)
    curb = concrete_mat("curb", C.srgb("#cfccc4"), rough=.75, scale=3)
    asphalt = concrete_mat("asphalt", C.srgb("#3b3d41"), rough=.9, scale=6)
    paint = C.pmat("road_paint", C.srgb("#efefe9"), rough=.55)
    yellow = C.pmat("road_yellow", C.srgb("#e8b23a"), rough=.55)

    H = C.ROOF
    # ---- hero tower body: curtain wall above the lobby, glass on the faces
    W, D = HX1 - HX0, HY1 - HY0
    core = C.box("hero_core", (W - .02, D - .02, H - LOBBY), (0, D / 2, LOBBY + (H - LOBBY) / 2), hero, glass)
    roof = C.box("hero_roof", (W, D, .4), (0, D / 2, H - .2), hero, roofm)
    # mullions (vertical) on the front and both sides, spandrels (horizontal) at every floor
    def array(o, count, offset):
        m = o.modifiers.new("arr", "ARRAY")
        m.count, m.use_relative_offset, m.use_constant_offset = count, False, True
        m.constant_offset_displace = offset
        return o
    n_front = int(round(W / BAY)) + 1
    mul = C.box("mullions_front", (.07, .15, H - LOBBY), (HX0, -.075, LOBBY + (H - LOBBY) / 2), hero, alu)
    array(mul, n_front, (BAY, 0, 0))
    n_side = int(round(D / BAY)) + 1
    for sx, nm in ((HX0, "mullions_left"), (HX1, "mullions_right")):
        o = C.box(nm, (.15, .07, H - LOBBY), (sx + (-.075 if sx < 0 else .075), HY0, LOBBY + (H - LOBBY) / 2), hero, alu)
        array(o, n_side, (0, BAY, 0))
    floors = int((H - LOBBY) / FLOOR)
    sp = C.box("spandrels_front", (W + .3, .12, .9), (0, -.06, LOBBY + .45), hero, dark_alu)
    array(sp, floors, (0, 0, FLOOR))
    for sx, nm in ((HX0, "spandrels_left"), (HX1, "spandrels_right")):
        o = C.box(nm, (.12, D + .3, .9), (sx + (-.06 if sx < 0 else .06), D / 2, LOBBY + .45), hero, dark_alu)
        array(o, floors, (0, 0, FLOOR))
    # parapet + cap (cap overhangs the facade by 10 cm)
    for nm, size, loc in (("parapet_front", (W, .3, C.PARAPET), (0, .15, H + C.PARAPET / 2)),
                          ("parapet_left", (.3, D, C.PARAPET), (HX0 + .15, D / 2, H + C.PARAPET / 2)),
                          ("parapet_right", (.3, D, C.PARAPET), (HX1 - .15, D / 2, H + C.PARAPET / 2)),
                          ("parapet_back", (W, .3, C.PARAPET), (0, D - .15, H + C.PARAPET / 2))):
        C.box(nm, size, loc, hero, stone, bevel=.01)
    C.box("cap_front", (W + .2, .5, .08), (0, .15, H + C.PARAPET + .04), hero, alu, bevel=.006)
    C.box("cap_left", (.5, D + .2, .08), (HX0 + .15, D / 2, H + C.PARAPET + .04), hero, alu, bevel=.006)
    C.box("cap_right", (.5, D + .2, .08), (HX1 - .15, D / 2, H + C.PARAPET + .04), hero, alu, bevel=.006)
    # rooftop plant
    C.box("penthouse", (16, 14, 6), (0, 24, H + 3), hero, stone, bevel=.03)
    for i, (x, y) in enumerate(((-12, 8), (-8, 8), (9, 9), (13, 30), (-14, 34))):
        C.box(f"hvac_{i}", (2.6, 1.8, 1.6), (x, y, H + .8), hero, alu, bevel=.03)
    # ---- lobby: recessed glass, columns, soffit, warm interior
    soffit = C.box("soffit", (W, RECESS + .3, .6), (0, RECESS / 2, LOBBY - .3), hero, stone)
    lobby_glass = C.box("lobby_glass", (W - 1, .04, LOBBY - .6), (0, RECESS, (LOBBY - .6) / 2), hero)
    lg = C.pmat("lobby_glass", C.srgb("#ffffff"), rough=.02)
    C.bsdf_of(lg).inputs["Transmission Weight"].default_value = 1.0
    lobby_glass.data.materials.append(lg)
    for i in range(int(W / 4.5) + 1):
        C.box(f"lobby_mullion_{i}", (.08, .1, LOBBY - .6), (HX0 + .5 + i * 4.5 * (W - 1) / (int(W / 4.5) * 4.5), RECESS - .06, (LOBBY - .6) / 2), hero, dark_alu)
    for x in (-18.0, -9.0, 9.0, 18.0):
        C.box(f"column_{int(x)}", (.9, .9, LOBBY - .6), (x, .45, (LOBBY - .6) / 2), hero, stone, bevel=.02)
    inner = C.pmat("lobby_interior", C.srgb("#d9cbb5"), rough=.6)
    C.box("lobby_floor", (W - 1, 14, .05), (0, RECESS + 7, .02), hero, C.pmat("lobby_floor", C.srgb("#8c7f70"), rough=.25))
    C.box("lobby_back", (W - 1, .2, LOBBY), (0, RECESS + 14, LOBBY / 2), hero, inner)
    C.box("lobby_ceiling", (W - 1, 14, .2), (0, RECESS + 7, LOBBY - .7), hero, inner)
    warm = C.pmat("ceiling_light", C.srgb("#fff1dc"), emit=C.srgb("#ffe7c4"), emit_strength=6.0)
    for i in range(6):
        C.box(f"ceiling_light_{i}", (W - 3, .35, .04), (0, RECESS + 1.5 + i * 2.2, LOBBY - .82), hero, warm)

    # ---- streets: one asphalt sheet, raised sidewalk slab per block, curbs, markings near the hero
    C.box("asphalt", (2600, 2600, .2), (0, 0, -.25), street, asphalt)
    rng = random.Random(7)
    for i in range(-6, 7):
        for j in range(-6, 7):
            x0, y0 = -ZONE / 2 + PITCH * i, PITCH * j
            cx, cy = x0 + ZONE / 2, y0 + ZONE / 2
            C.box(f"walk_{i}_{j}", (ZONE + 2 * WALK, ZONE + 2 * WALK, .15), (cx, cy, -.075), street, walk if abs(i) <= 2 and abs(j) <= 2 else curb)
            if (i, j) == (0, 0):
                continue
            dist = math.hypot(i, j)
            if (i, j) in PARKS:
                park(f"park_{i}_{j}", cx, cy, blocks, rng)
                continue
            # the zone is split into parcels; each parcel is almost filled by one building, taller nearer the hero
            nx, ny = rng.choice((1, 2, 2, 3)), rng.choice((1, 2, 2))
            for a in range(nx):
                for b in range(ny):
                    pw, pd = ZONE / nx, ZONE / ny
                    w, d = pw - rng.uniform(1.5, 4), pd - rng.uniform(1.5, 4)
                    h = max(16.0, rng.lognormvariate(math.log(60), .6) * max(.45, 1.3 - .1 * dist))
                    h = min(h, 285.0)
                    bx, by = x0 + (a + .5) * pw, y0 + (b + .5) * pd
                    style = rng.choice(STYLES)
                    nm = f"bld_{i}_{j}_{a}{b}"
                    C.box(nm, (w, d, h), (bx, by, h / 2), blocks, style)
                    if h > 70 and rng.random() < .45:   # setback crown
                        C.box(nm + "_top", (w * .68, d * .68, h * .1), (bx, by, h + h * .05), blocks, style)
                    if rng.random() < .7:
                        C.box(nm + "_hvac", (min(6, w * .3), min(5, d * .3), 2.2), (bx + rng.uniform(-w / 5, w / 5), by + rng.uniform(-d / 5, d / 5), h + 1.1), blocks, roofm)
    # the hero block also holds two neighbours of the tower
    s = STYLES
    C.box("neighbour_left", (ZONE / 2 - HX1 - 4, 50, 168), ((-ZONE / 2 + HX0 - 4) / 2, 25 + 6, 84), blocks, s[0])
    C.box("neighbour_right", (ZONE / 2 - HX1 - 4, 46, 112), ((ZONE / 2 + HX1 + 4) / 2, 23 + 8, 56), blocks, s[2])
    # lane markings and crosswalks on the hero street (road between y=-21 and y=-7)
    for k in range(-30, 31):
        C.box(f"lane_{k}", (3.0, .14, .02), (k * 9.0, -14.0, -.14), street, yellow)
    for side in (-1, 1):
        for k in range(10):
            C.box(f"zebra_{side}_{k}", (.55, 6.0, .02), (side * (ZONE / 2 + WALK + 7) + (k - 4.5) * 1.1, -14.0 + 0, -.14), street, paint)
    for y in (-8.5, -19.5):
        C.box(f"edge_line_{y}", (1200, .12, .02), (0, y, -.14), street, paint)
    print("city built:", len(city.all_objects), "objects")


def _styles():
    return [
        facade_mat("fac_stone", C.srgb("#d8d0c0"), C.srgb("#1d2733"), 1.8, 3.6),
        facade_mat("fac_blue_glass", C.srgb("#c9d0d6"), C.srgb("#23405a"), 1.5, 3.8, win_w=.9, win_b=.08, win_t=.92, glass_rough=.04),
        facade_mat("fac_brick", C.srgb("#a35f45"), C.srgb("#1b2129"), 2.0, 3.4, win_w=.55),
        facade_mat("fac_white_ribbon", C.srgb("#e7e7e3"), C.srgb("#2a3946"), 3.0, 3.6, ribbon=True, win_b=.35, win_t=.85),
        facade_mat("fac_sand", C.srgb("#c9b597"), C.srgb("#202832"), 1.6, 3.5, win_w=.5),
        facade_mat("fac_grey_glass", C.srgb("#8f979e"), C.srgb("#33414d"), 1.5, 4.0, win_w=.92, win_b=.1, win_t=.95, glass_rough=.05),
    ]


STYLES = _styles()

if __name__ == "__main__":
    build()
