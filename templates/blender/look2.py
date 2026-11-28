"""Second look pass after review: city to the horizon (instanced copies of the Manhattan tile), distance haze in the
city material, a bluer consistent sky, navy 'vacuum' sky, warmer softer sun, frameless lobby glass."""
import os
import bpy, math, sys, importlib
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
importlib.reload(C)

HAZE = "#a9d3f0"
VAC_KEYS = ((0, 0), (188, 0), (216, 1), (392, 1), (404, 0))


def city_tile_collection():
    root = bpy.data.objects["Sketchfab_model.003"]
    tile = bpy.data.collections.get("CityTile")
    if tile is None:
        tile = bpy.data.collections.new("CityTile")
        bpy.context.scene.collection.children.link(tile)
        for o in [root] + list(root.children_recursive):
            C.link(o, tile)
    return tile


def copies(tile):
    holder = C.col("CityCopies")
    for o in list(holder.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    # tile world bbox ~ x -1171..1272, y -599..2285
    spots = [((0, -1198, 0), math.pi), ((2443, 0, 0), 0.0), ((-2443, 0, 0), 0.0),
             ((2443, -1198, 0), math.pi), ((-2443, -1198, 0), math.pi), ((0, 5770, 0), math.pi)]
    for i, (loc, rot) in enumerate(spots):
        e = bpy.data.objects.new(f"city_copy_{i}", None)
        e.instance_type, e.instance_collection = 'COLLECTION', tile
        e.location, e.rotation_euler = loc, (0, 0, rot)
        holder.objects.link(e)
    ground = bpy.data.objects.get("far_ground")
    if ground is None:
        ground = C.box("far_ground", (30000, 30000, .2), (0, 0, -1.6), holder,
                       C.pmat("far_ground", C.srgb("#7d8790"), rough=.95))
    return holder


def haze_material(m):
    """Mix the surface toward the horizon colour with camera distance (and toward navy while the 'vacuum' is on)."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    if any(n.label == "haze_mix" for n in nt.nodes):
        return
    src = out.inputs["Surface"].links[0].from_socket
    t = C.NT(m)
    t.x = 400
    cd = t.n("ShaderNodeCameraData")
    d = t.math("DIVIDE", t.math("SUBTRACT", cd.outputs["View Distance"], 350.0), 2600.0, clamp=True)
    fac = t.math("MULTIPLY", t.math("POWER", d, .8), .82)
    vac = t.n("ShaderNodeValue")
    vac.label = vac.name = "vac"
    for f, v in VAC_KEYS:
        vac.outputs[0].default_value = v
        vac.outputs[0].keyframe_insert("default_value", frame=f)
    hz = t.mixc(vac.outputs[0], C.srgb(HAZE), C.srgb("#0d1a3a"))
    em = t.n("ShaderNodeEmission", in_Strength=1.0)
    t.ln(hz, em.inputs["Color"])
    mix = t.n("ShaderNodeMixShader")
    mix.label = "haze_mix"
    t.ln(fac, mix.inputs[0])
    t.ln(src, mix.inputs[1])
    t.ln(em.outputs[0], mix.inputs[2])
    t.ln(mix.outputs[0], out.inputs["Surface"])


def sky():
    w = bpy.data.worlds["Sky"]
    nt = w.node_tree
    # recolour the gradient stops: find the mix nodes by their constant colours
    for n in nt.nodes:
        if n.type == 'MIX' and n.data_type == 'RGBA':
            for sock in n.inputs:
                if sock.type == 'RGBA' and not sock.is_linked:
                    c = tuple(round(x, 3) for x in sock.default_value[:3])
                    rep = {tuple(round(x, 3) for x in C.srgb("#b4ecf7")): C.srgb("#a9d3f0"),
                           tuple(round(x, 3) for x in C.srgb("#1594c8")): C.srgb("#3d8fe0"),
                           tuple(round(x, 3) for x in C.srgb("#a9dcea")): C.srgb("#a9d3f0"),
                           tuple(round(x, 3) for x in C.srgb("#020306")): C.srgb("#0a1530")}
                    if c in rep:
                        sock.default_value = (*rep[c], 1)


def sun():
    s = bpy.data.objects["Sun"]
    s.data.energy = 5.0
    s.data.angle = math.radians(4)
    s.data.color = C.srgb("#ffe7c6")


def lobby():
    for o in list(bpy.data.objects):
        if o.name.startswith("lobby_mullion"):
            bpy.data.objects.remove(o, do_unlink=True)


def run():
    tile = city_tile_collection()
    copies(tile)
    mats = {s.material for o in tile.all_objects if o.type == 'MESH' for s in o.material_slots if s.material}
    mats.add(bpy.data.materials["far_ground"])
    for m in mats:
        haze_material(m)
    sky()
    sun()
    lobby()
    print("look2 done", [m.name for m in mats])


if __name__ == "__main__":
    run()
