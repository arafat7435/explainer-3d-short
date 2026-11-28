"""Third look pass (client notes: flat characters, sky changing, washed-out graphics):
one constant saturated cyan sky (no 'vacuum' change), lighter haze, AgX Punchy, livelier skin and hair,
a key/rim light rig on the man, crisper sun."""
import os
import bpy, math, sys, importlib
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
importlib.reload(C)


def constant_sky():
    w = bpy.data.worlds["Sky"]
    vac = w.node_tree.nodes["vacuum"].outputs[0]
    w.animation_data_clear()
    vac.default_value = 0.0
    for n in w.node_tree.nodes:
        if n.type == 'MIX' and n.data_type == 'RGBA':
            for sock in n.inputs:
                if sock.type == 'RGBA' and not sock.is_linked:
                    c = tuple(round(x, 3) for x in sock.default_value[:3])
                    rep = {tuple(round(x, 3) for x in C.srgb("#a9d3f0")): C.srgb("#8fd0f7"),
                           tuple(round(x, 3) for x in C.srgb("#3d8fe0")): C.srgb("#1f8fe6")}
                    if c in rep:
                        sock.default_value = (*rep[c], 1)
    for m in bpy.data.materials:
        if m.node_tree and "vac" in m.node_tree.nodes:
            m.node_tree.animation_data_clear()
            m.node_tree.nodes["vac"].outputs[0].default_value = 0.0


def lighter_haze():
    for m in bpy.data.materials:
        if not m.node_tree:
            continue
        for n in m.node_tree.nodes:
            if n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - .82) < 1e-6:
                n.inputs[1].default_value = .55
            if n.type == 'MATH' and n.operation == 'SUBTRACT' and abs(n.inputs[1].default_value - 350.0) < 1e-6:
                n.inputs[1].default_value = 700.0
            if n.type == 'MIX' and n.data_type == 'RGBA' and m.name in ("BuildingMat-00360", "far_ground"):
                for sock in n.inputs:
                    if sock.type == 'RGBA' and not sock.is_linked and tuple(round(x, 3) for x in sock.default_value[:3]) == tuple(round(x, 3) for x in C.srgb("#a9d3f0")):
                        sock.default_value = (*C.srgb("#9fd6f7"), 1)


def grade():
    sc = bpy.context.scene
    vs = sc.view_settings
    vs.view_transform = 'AgX'
    try:
        vs.look = 'AgX - Punchy'
    except Exception:
        pass
    vs.exposure = -0.15
    s = bpy.data.objects["Sun"]
    s.data.angle = math.radians(1.2)
    s.data.energy = 5.5


def skin():
    for nm in ("Walker.body", "Dropper.body"):
        o = bpy.data.objects.get(nm)
        if not o:
            continue
        for sl in o.material_slots:
            g = next(n for n in sl.material.node_tree.nodes if n.type == 'GROUP')
            vals = {"colorMixIn": (1.0, .42, .32, 1), "colorMixInStrength": .1, "Roughness": .36, "Contrast": .22,
                    "Brightness": -.02, "Clearcoat": .18, "Pore strength": .35, "SSS strength": .45}
            for k, v in vals.items():
                if k in g.inputs:
                    g.inputs[k].default_value = v
        for md in o.modifiers:
            if md.type == 'SUBSURF':
                md.render_levels = 2


def hair():
    for o in bpy.data.objects:
        if o.name.startswith(("Walker.short", "Dropper.short")):
            for sl in o.material_slots:
                b = C.bsdf_of(sl.material)
                b.inputs["Roughness"].default_value = .62
                b.inputs["Specular IOR Level"].default_value = .35
                b.inputs["Coat Weight"].default_value = 0.0


def light_rig():
    """Key (warm, front-left high), rim (cool, behind) and a soft fill around the man's head; they only reach the plaza."""
    import animate as A
    head = A.crown_at(775) + Vector((0, -.06, -.12))
    col = C.col("CharLights")

    def area(name, off, energy, size, color):
        o = bpy.data.objects.get(name)
        if o is None:
            o = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA'))
            col.objects.link(o)
        loc = head + Vector(off)
        o.data.energy, o.data.size, o.data.color, o.data.shape = energy, size, C.srgb(color), 'DISK'
        o.location = loc
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = C.look_quat(loc, head)
        o.data.use_custom_distance = True
        o.data.cutoff_distance = 6.0
    area("Key", (1.2, -1.6, 1.0), 120, 1.0, "#ffe0bd")
    area("Rim", (-1.0, 1.4, .7), 140, .8, "#e6f4ff")
    area("Fill", (-1.4, -1.2, -.3), 25, 2.0, "#cfe6ff")


def run():
    constant_sky()
    lighter_haze()
    grade()
    skin()
    hair()
    light_rig()
    print("look3 done")


if __name__ == "__main__":
    run()
