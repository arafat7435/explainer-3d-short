"""Downtown-Dubai style set: hero supertall with a sky terrace at 405 m, plaza, palm boulevard, lake promenade, lake,
Burj Khalifa across the water, the Sketchfab skyscraper pack around the lake, and rounded mid-rise filler."""
import os
import math
import random
import sys
import importlib
import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import city as CT
importlib.reload(C)
importlib.reload(CT)

BAY, FLOOR = CT.BAY, CT.FLOOR
HX0, HX1, HY0, HY1 = CT.HX0, CT.HX1, CT.HY0, CT.HY1
LOBBY, RECESS = CT.LOBBY, CT.RECESS
TERRACE = 6.0                     # depth of the sky terrace in front of the crown
LAKE_Y0, LAKE_Y1, LAKE_X = -46.0, -430.0, 440.0


def array(o, count, offset):
    m = o.modifiers.new("arr", "ARRAY")
    m.count, m.use_relative_offset, m.use_constant_offset = count, False, True
    m.constant_offset_displace = offset
    return o


def rounded(o, r, seg=4):
    m = o.modifiers.new("round", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit = r, seg, 'ANGLE', math.radians(60)
    m.affect = 'EDGES'
    return o


def mats():
    M = {}
    M["glass"] = CT.curtain_glass()
    M["alu"] = C.pmat("aluminium", C.srgb("#c7ccd1"), rough=.3, metal=.85)
    M["dark_alu"] = C.pmat("dark_aluminium", C.srgb("#2d3136"), rough=.35, metal=.8)
    M["stone"] = CT.concrete_mat("stone_light", C.srgb("#ddd6ca"), rough=.65, scale=3)
    M["plaza"] = CT.concrete_mat("plaza_paving", C.srgb("#d9d0c1"), tile=.9, groove=.006, rough=.6, scale=4)
    M["paving"] = CT.concrete_mat("city_paving", C.srgb("#d2c8b6"), tile=2.4, groove=.03, rough=.75, scale=1.5)
    M["asphalt"] = CT.concrete_mat("asphalt", C.srgb("#3a3c40"), rough=.88, scale=6)
    M["curb"] = CT.concrete_mat("curb", C.srgb("#e2ded6"), rough=.7, scale=3)
    M["grass"] = CT.concrete_mat("grass", C.srgb("#5d8c3c"), rough=.95, scale=8)
    M["paint"] = C.pmat("road_paint", C.srgb("#f2f2ec"), rough=.5)
    M["water"] = water_mat()
    rail = C.pmat("balustrade_glass", C.srgb("#dfeaf0"), rough=.02)
    C.bsdf_of(rail).inputs["Transmission Weight"].default_value = 1.0
    M["rail_glass"] = rail
    return M


def water_mat():
    m = bpy.data.materials.get("lake_water") or bpy.data.materials.new("lake_water")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    t = C.NT(m)
    tc = t.n("ShaderNodeTexCoord")
    n1 = t.n("ShaderNodeTexNoise", in_Scale=.9, in_Detail=6.0, in_Roughness=.55)
    t.ln(tc.outputs["Object"], n1.inputs["Vector"])
    n2 = t.n("ShaderNodeTexNoise", in_Scale=.05, in_Detail=2.0)
    t.ln(tc.outputs["Object"], n2.inputs["Vector"])
    colr = t.mixc(n2.outputs["Fac"], C.srgb("#0e4a5e"), C.srgb("#17627a"))
    b = t.n("ShaderNodeBsdfPrincipled")
    t.ln(colr, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .04
    b.inputs["Specular IOR Level"].default_value = .7
    bump = t.n("ShaderNodeBump", in_Strength=.12, in_Distance=.05)
    t.ln(n1.outputs["Fac"], bump.inputs["Height"])
    t.ln(bump.outputs[0], b.inputs["Normal"])
    out = t.n("ShaderNodeOutputMaterial")
    t.ln(b.outputs[0], out.inputs[0])
    return m


# ---------------------------------------------------------------- hero tower
def hero(M, c):
    H = C.ROOF
    W, D = HX1 - HX0, HY1 - HY0
    C.box("hero_core", (W - .02, D - .02, H - LOBBY), (0, D / 2, LOBBY + (H - LOBBY) / 2), c, M["glass"])
    n_front = int(round(W / BAY)) + 1
    mul = C.box("mullions_front", (.07, .15, H - LOBBY), (HX0, -.075, LOBBY + (H - LOBBY) / 2), c, M["alu"])
    array(mul, n_front, (BAY, 0, 0))
    n_side = int(round(D / BAY)) + 1
    for sx, nm in ((HX0, "mullions_left"), (HX1, "mullions_right")):
        o = C.box(nm, (.15, .07, H - LOBBY), (sx + (-.075 if sx < 0 else .075), HY0, LOBBY + (H - LOBBY) / 2), c, M["alu"])
        array(o, n_side, (0, BAY, 0))
    floors = int((H - LOBBY) / FLOOR)
    sp = C.box("spandrels_front", (W + .3, .12, .9), (0, -.06, LOBBY + .45), c, M["dark_alu"])
    array(sp, floors, (0, 0, FLOOR))
    for sx, nm in ((HX0, "spandrels_left"), (HX1, "spandrels_right")):
        o = C.box(nm, (.12, D + .3, .9), (sx + (-.06 if sx < 0 else .06), D / 2, LOBBY + .45), c, M["dark_alu"])
        array(o, floors, (0, 0, FLOOR))
    # sky terrace at the roof: stone deck, glass balustrade with a steel handrail
    C.box("terrace_deck", (W + .1, D + .1, .3), (0, D / 2, H + .15), c, M["plaza"])
    C.box("terrace_edge", (W + .2, .35, .35), (0, .1, H + .17), c, M["alu"], bevel=.01)
    for nm, size, loc in (("rail_front", (W, .02, 1.0), (0, .12, H + .3 + .5)),
                          ("rail_left", (.02, D, 1.0), (HX0 + .12, D / 2, H + .3 + .5)),
                          ("rail_right", (.02, D, 1.0), (HX1 - .12, D / 2, H + .3 + .5))):
        C.box(nm, size, loc, c, M["rail_glass"])
    for nm, size, loc in (("handrail_front", (W, .07, .05), (0, .12, H + 1.33)),
                          ("handrail_left", (.07, D, .05), (HX0 + .12, D / 2, H + 1.33)),
                          ("handrail_right", (.07, D, .05), (HX1 - .12, D / 2, H + 1.33))):
        C.box(nm, size, loc, c, M["alu"], bevel=.015)
    for i in range(int(W / 3) + 1):     # balustrade posts
        C.box(f"post_{i}", (.05, .05, 1.0), (HX0 + .3 + i * (W - .6) / int(W / 3), .12, H + .8), c, M["alu"])
    # crown: two set-back glass tiers and a spire
    for k, (inset, y_in, h0, h1) in enumerate(((3.5, TERRACE, H + .3, H + 52), (8.5, 12.0, H + 52, H + 96))):
        w, d = W - 2 * inset, D - y_in - inset
        t = C.box(f"crown_{k}", (w, d, h1 - h0), (0, y_in + d / 2, (h0 + h1) / 2), c, M["glass"])
        rounded(t, 2.5, 5)
        fins = C.box(f"crown_fins_{k}", (.08, .2, h1 - h0), (-w / 2 + .5, y_in - .1, (h0 + h1) / 2), c, M["alu"])
        array(fins, int((w - 1) / BAY) + 1, (BAY, 0, 0))
        C.box(f"crown_band_{k}", (w + .4, d + .4, .8), (0, y_in + d / 2, h1 - .4), c, M["alu"])
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=2.2, radius2=.15, depth=70, location=(0, 24, H + 96 + 35))
    sp = bpy.context.active_object
    sp.name = "spire"
    C.link(sp, c)
    sp.data.materials.append(M["alu"])
    sp.data.shade_smooth()
    # lobby: recessed glass under a soffit, stone columns, warm interior
    C.box("soffit", (W, RECESS + .3, .6), (0, RECESS / 2, LOBBY - .3), c, M["stone"])
    lg = C.box("lobby_glass", (W - 1, .04, LOBBY - .6), (0, RECESS, (LOBBY - .6) / 2), c)
    lgm = C.pmat("lobby_glass", C.srgb("#ffffff"), rough=.02)
    C.bsdf_of(lgm).inputs["Transmission Weight"].default_value = 1.0
    lg.data.materials.append(lgm)
    for i in range(10):
        C.box(f"lobby_mullion_{i}", (.08, .1, LOBBY - .6), (HX0 + .5 + i * (W - 1) / 9, RECESS - .06, (LOBBY - .6) / 2), c, M["dark_alu"])
    for x in (-18.0, -9.0, 9.0, 18.0):
        C.box(f"column_{int(x)}", (.9, .9, LOBBY - .6), (x, .45, (LOBBY - .6) / 2), c, M["stone"], bevel=.02)
    inner = C.pmat("lobby_interior", C.srgb("#dccdb6"), rough=.6)
    C.box("lobby_floor", (W - 1, 14, .05), (0, RECESS + 7, .02), c, C.pmat("lobby_floor", C.srgb("#8c7f70"), rough=.22))
    C.box("lobby_back", (W - 1, .2, LOBBY), (0, RECESS + 14, LOBBY / 2), c, inner)
    C.box("lobby_ceiling", (W - 1, 14, .2), (0, RECESS + 7, LOBBY - .7), c, inner)
    warm = C.pmat("ceiling_light", C.srgb("#fff1dc"), emit=C.srgb("#ffe7c4"), emit_strength=6.0)
    for i in range(6):
        C.box(f"ceiling_light_{i}", (W - 3, .35, .04), (0, RECESS + 1.5 + i * 2.2, LOBBY - .82), c, warm)


# ---------------------------------------------------------------- ground
def ground(M, c):
    # base: light paving everywhere, then asphalt roads, plaza, promenade, lake
    C.box("ground", (4000, 4000, .2), (0, 0, -.35), c, M["paving"])
    # boulevard: two carriageways (y -30..-21, -19..-10) and a planted median
    C.box("road_main", (2400, 20, .2), (0, -20, -.25), c, M["asphalt"])
    C.box("median", (2400, 2.4, .2), (0, -20, -.08), c, M["grass"])
    C.box("median_curb_a", (2400, .25, .22), (0, -18.7, -.08), c, M["curb"])
    C.box("median_curb_b", (2400, .25, .22), (0, -21.3, -.08), c, M["curb"])
    for y in (-10.1, -29.9):
        C.box(f"curb_{y}", (2400, .3, .2), (0, y, -.07), c, M["curb"])
    for k in range(-80, 81):
        for y in (-13.3, -16.0, -24.0, -26.7):
            C.box(f"dash_{k}_{y}", (3.0, .14, .02), (k * 9.0, y, -.14), c, M["paint"])
    for x in (-75.0, 75.0):     # zebra crossings at the side streets
        for k in range(12):
            C.box(f"zebra_{x}_{k}", (6.0, .6, .02), (x, -11.5 - k * 1.5, -.14), c, M["paint"])
    # plaza in front of the hero (y -10..0) and sides
    C.box("plaza", (160, 10, .15), (0, -5, -.075), c, M["plaza"])
    # promenade along the lake (y -46..-30) with a lawn strip
    C.box("promenade", (2*LAKE_X + 200, 16, .15), (0, -38, -.075), c, M["plaza"])
    C.box("lawn_strip", (2*LAKE_X + 200, 4, .16), (0, -33.5, -.07), c, M["grass"])
    # lake: water slightly below a stone edge
    lake_w, lake_d = 2 * LAKE_X, LAKE_Y0 - LAKE_Y1
    C.box("lake_water", (lake_w, lake_d, .1), (0, (LAKE_Y0 + LAKE_Y1) / 2, -1.2), c, M["water"])
    C.box("lake_wall_n", (lake_w + 2, .6, 1.4), (0, LAKE_Y0 - .3, -.6), c, M["curb"])
    C.box("lake_wall_s", (lake_w + 2, .6, 1.4), (0, LAKE_Y1 + .3, -.6), c, M["curb"])
    for x in (-LAKE_X, LAKE_X):
        C.box(f"lake_wall_{x}", (.6, lake_d, 1.4), (x, (LAKE_Y0 + LAKE_Y1) / 2, -.6), c, M["curb"])
    # hole in the ground under the lake (ground sits above the water): cut with a boolean
    g = bpy.data.objects["ground"]
    cutter = C.box("lake_cut", (lake_w, lake_d, 2), (0, (LAKE_Y0 + LAKE_Y1) / 2, 0), c)
    b = g.modifiers.new("lake", "BOOLEAN")
    b.object, b.operation, b.solver = cutter, 'DIFFERENCE', 'EXACT'
    cutter.hide_render = cutter.hide_viewport = True
    # side streets and a road grid beyond the lake
    for x in (-75.0, 75.0, -215.0, 215.0, -355.0, 355.0):
        C.box(f"street_x_{x}", (16, 1400, .2), (x, 600, -.24), c, M["asphalt"])
    for y in (130.0, 270.0, 410.0):
        C.box(f"street_y_{y}", (2400, 16, .2), (0, y, -.24), c, M["asphalt"])
    for y in (-520.0, -660.0, -800.0):
        C.box(f"street_far_{y}", (2400, 16, .2), (0, y, -.24), c, M["asphalt"])
    for x in (-560.0, -700.0, 560.0, 700.0):
        C.box(f"street_side_{x}", (16, 2400, .2), (x, 0, -.24), c, M["asphalt"])


# ---------------------------------------------------------------- filler mid-rises
LANDMARK_SPOTS = {}


STREETS_X = (-75, 75, -215, 215, -355, 355, -560, -700, 560, 700)
BURJ_XY = Vector((-40.0, -820.0))


def filler(c, pack_src):
    """Dense jittered grid out to ~2 km. Near the Burj and the lake the towers get tall; a share of slots
    are instances of the Sketchfab tower pack so the skyline has real silhouettes, not just boxes."""
    rng = random.Random(11)
    styles = CT.STYLES
    boxes = inst = 0
    step = 62.0
    for gx in range(-30, 31):
        for gy in range(-34, 18):
            x, y = gx * step + rng.uniform(-14, 14), gy * step + 31 + rng.uniform(-14, 14)
            p = Vector((x, y))
            if -LAKE_X - 45 < x < LAKE_X + 45 and LAKE_Y1 - 45 < y < 0:
                continue
            if abs(x) < 80 and -50 < y < 120:
                continue
            if (p - BURJ_XY).length < 120:
                continue
            if any((p - Vector(q)).length < r for q, r in LANDMARK_SPOTS.values()):
                continue
            if y > -20 and any(abs(x - sx) < 24 for sx in STREETS_X):
                continue
            if rng.random() < .12:
                continue                                   # open lots keep the grid from looking stamped
            d_hero, d_burj = p.length, (p - BURJ_XY).length
            core = max(0.0, 1 - d_burj / 900) + max(0.0, 1 - d_hero / 500) * .6
            far = d_hero > 650
            if far and rng.random() < .22 + .25 * core:
                k = rng.randint(1, 7)
                e = bpy.data.objects.new(f"tw_{gx}_{gy}", None)
                e.instance_type, e.instance_collection = 'COLLECTION', pack_src[k]
                s = rng.uniform(.55, .95) * (1 + .35 * core)
                e.location = (x, y, 0)
                e.scale = (s, s, s * rng.uniform(.8, 1.15))
                e.rotation_euler = (0, 0, rng.choice((0, math.pi / 2, math.pi, -math.pi / 2)) + rng.uniform(-.15, .15))
                c.objects.link(e)
                inst += 1
                continue
            w, dp = rng.uniform(24, 44), rng.uniform(24, 44)
            h = rng.lognormvariate(math.log(45 + 110 * core), .5)
            h = max(16.0, min(h, 300.0))
            st = rng.choice(styles)
            nm = f"mid_{gx}_{gy}"
            o = C.box(nm, (w, dp, h), (x, y, h / 2), c, st)
            if rng.random() < .55:
                rounded(o, rng.uniform(3, 9), 5)
            if h > 70 and rng.random() < .5:
                t = C.box(nm + "_top", (w * .68, dp * .68, h * .12), (x, y, h + h * .06), c, st)
                rounded(t, 2, 4)
            if rng.random() < .45:
                C.box(nm + "_podium", (w + 14, dp + 14, 8), (x, y, 4), c, rng.choice(styles))
            boxes += 1
    print("filler boxes:", boxes, "tower instances:", inst)


# ---------------------------------------------------------------- landmarks
def landmark_world_bbox(root):
    pts = [o.matrix_world @ Vector(cn) for o in root.children_recursive if o.type == 'MESH' for cn in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def place(root, xy, scale=1.0, rot=0.0):
    """Move/scale/rotate a hierarchy so its footprint centre sits at xy and its base on z=0."""
    lo, hi = landmark_world_bbox(root)
    base = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    T = (Matrix.Translation((xy[0], xy[1], 0)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(scale, 4) @ Matrix.Translation(-base))
    root.matrix_world = T @ root.matrix_world
    bpy.context.view_layer.update()
    lo, hi = landmark_world_bbox(root)
    return lo, hi


def landmarks(c):
    burj = bpy.data.objects.get("Sketchfab_model")
    pack = {i: bpy.data.objects.get(f"Skyscraper{i}") for i in range(1, 8)}
    glass = bpy.data.materials["hero_glass"]
    for o in [burj] + list(burj.children_recursive):
        C.link(o, c)
    for i, e in pack.items():
        mw = e.matrix_world.copy()
        e.parent = None
        e.matrix_world = mw
        for o in [e] + list(e.children_recursive):
            C.link(o, c)
    spots = {
        "burj": (burj, (-40.0, -820.0), 1.0, math.radians(20)),
        5: (pack[5], (250.0, -560.0), 1.2, 0.3),
        4: (pack[4], (-330.0, -560.0), 1.15, -.2),
        6: (pack[6], (400.0, -300.0), 1.2, .5),
        3: (pack[3], (-420.0, -250.0), 1.25, 0.0),
        1: (pack[1], (170.0, 190.0), 1.2, .2),
        2: (pack[2], (-190.0, 200.0), 1.2, -.3),
        7: (pack[7], (520.0, -90.0), 1.15, 1.4),
    }
    pack_src = {}
    for k, (root, xy, s, r) in spots.items():
        if k != "burj":   # keep an untransformed copy of each pack tower as an instancing source (base at origin)
            sc = C.col(f"TowerSrc{k}", C.col("TowerSrc"))
            if not sc.objects:
                place(root, (0, 0), 1.0, 0.0)
                for o in [root] + list(root.children_recursive):
                    d = o.copy()
                    sc.objects.link(d)
                ids = {o.name: o for o in sc.objects}
                for o in [root] + list(root.children_recursive):
                    if o.parent is not None:
                        pass
                for d in sc.objects:   # re-parent the copies among themselves
                    if d.parent is not None and d.parent.name + ".001" in ids:
                        mw = d.matrix_world.copy()
                        d.parent = ids[d.parent.name + ".001"]
                        d.matrix_world = mw
            pack_src[k] = sc
        lo, hi = place(root, xy, s, r)
        LANDMARK_SPOTS[k] = (xy, max(hi.x - lo.x, hi.y - lo.y) / 2 + 30)
        print("landmark", k, [round(v) for v in xy], "h", round(hi.z))
    lc = bpy.context.view_layer.layer_collection.children["City"].children.get("Landmarks")
    for top in bpy.context.view_layer.layer_collection.children:
        if top.name == "TowerSrc":
            top.exclude = True
    return pack_src
    # unify their materials with the hero palette
    wall = bpy.data.materials["aluminium"]
    for m in bpy.data.materials:
        if m.name.startswith("Glass") or m.name.startswith("Vitres"):
            nt = m.node_tree
            b = C.bsdf_of(m)
            for l in list(b.inputs["Base Color"].links):
                nt.links.remove(l)
            b.inputs["Base Color"].default_value = (*C.srgb("#22384c"), 1)
            b.inputs["Roughness"].default_value = .05
            b.inputs["Metallic"].default_value = .0
            b.inputs["Specular IOR Level"].default_value = .62
        if m.name.startswith("Wall") or m.name.startswith("Rebord"):
            b = C.bsdf_of(m)
            for l in list(b.inputs["Base Color"].links):
                m.node_tree.links.remove(l)
            b.inputs["Base Color"].default_value = (*C.srgb("#d5d9dd"), 1)
            b.inputs["Roughness"].default_value = .35
            b.inputs["Metallic"].default_value = .7


# ---------------------------------------------------------------- palms
def palms(c):
    src = C.col("PalmSrc")
    root = bpy.data.objects.get("Sketchfab_model.002")
    if root is not None:
        lo, hi = landmark_world_bbox(root)
        place(root, (0, 0), 1.0, 0.0)
        for o in [root] + list(root.children_recursive):
            C.link(o, src)
    lc = bpy.context.view_layer.layer_collection.children.get("PalmSrc")
    if lc:
        lc.exclude = True
    rng = random.Random(3)
    spots = []
    for k in range(-40, 41):
        spots.append((k * 14.0 + 7, -20.0))            # median
        spots.append((k * 12.0, -33.5))                 # lake lawn
    for x in (-30, -15, 15, 30):
        spots.append((x, -8.0))                         # plaza front
    n = 0
    for x, y in spots:
        if abs(x) > 600:
            continue
        e = bpy.data.objects.new(f"palm_{n}", None)
        e.instance_type, e.instance_collection = 'COLLECTION', src
        s = rng.uniform(.85, 1.15)
        e.location, e.scale, e.rotation_euler = (x + rng.uniform(-.6, .6), y + rng.uniform(-.3, .3), -.1), (s, s, s), (0, 0, rng.uniform(0, 6.28))
        c.objects.link(e)
        n += 1
    print("palms:", n)


def build():
    for name in ("HeroTower", "Street", "Blocks", "Ground", "Filler", "Palms"):
        C.clear_collection(name)
    city = C.col("City")
    M = mats()
    hero(M, C.col("HeroTower", city))
    ground(M, C.col("Ground", city))
    landmarks(C.col("Landmarks", city))
    filler(C.col("Filler", city))
    palms(C.col("Palms", city))
    for nm in ("Sketchfab_model.001", "Skyscrapers.fbx", "RootNode"):
        o = bpy.data.objects.get(nm)
        if o and not o.children:
            bpy.data.objects.remove(o, do_unlink=True)


if __name__ == "__main__":
    build()
