"""Hero props: a BIC-style ballpoint pen built in code (tip at -Z, origin at its centre) and penny material touch-up."""
import os
import bpy, bmesh, math, sys, importlib
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
importlib.reload(C)


def _cyl(bm, r0, r1, z0, z1, seg, cap0=True, cap1=True, rot=0.0):
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=z1 - z0,
                                matrix=Matrix.Translation((0, 0, (z0 + z1) / 2)) @ Matrix.Rotation(rot, 4, 'Z'))
    return res["verts"]


def part(name, builder, mat, parent, smooth=True, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    builder(bm)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    C.col("Props").objects.link(o)
    o.parent = parent
    me.materials.append(mat)
    if smooth:
        me.shade_smooth()
        try:
            me.set_sharp_from_angle(angle=math.radians(40))
        except Exception:
            pass
    if bevel:
        m = o.modifiers.new("bv", "BEVEL")
        m.width, m.segments, m.limit_method = bevel, 2, 'ANGLE'
    return o


def pen():
    """BIC Cristal style: clear hexagonal barrel, blue ink tube inside, blue end plug, white cone, brass point (tip at -Z)."""
    old = bpy.data.objects.get("Pen")
    if old:
        for o in [old] + list(old.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    root = bpy.data.objects.new("Pen", None)
    root.empty_display_size = .08
    C.col("Props").objects.link(root)
    body = bpy.data.materials.get("pen_clear") or bpy.data.materials.new("pen_clear")
    body.use_nodes = True
    b = C.bsdf_of(body)
    b.inputs["Base Color"].default_value = (*C.srgb("#2f6fe0"), 1)
    b.inputs["Roughness"].default_value = .12
    b.inputs["Transmission Weight"].default_value = 0.0
    b.inputs["IOR"].default_value = 1.49
    b.inputs["Coat Weight"].default_value = .3
    try:
        body.surface_render_method = 'DITHERED'
        body.use_raytrace_refraction = True
    except Exception:
        pass
    ink = C.pmat("pen_ink", C.srgb("#1638a8"), rough=.3)
    tube = C.pmat("pen_tube", C.srgb("#f4f4f2"), rough=.25)
    blue = C.pmat("pen_blue", C.srgb("#1e47c9"), rough=.28, spec=.5)
    white = C.pmat("pen_white", C.srgb("#f3f2ee"), rough=.3)
    brass = C.pmat("pen_brass", C.srgb("#d6ad5e"), rough=.22, metal=1.0)
    L = .074
    part("pen_barrel", lambda bm: _cyl(bm, .0042, .0042, -L + .017, L - .006, 6), body, root, bevel=.0005)
    part("pen_tube", lambda bm: _cyl(bm, .0016, .0016, -L + .017, L - .008, 16), tube, root)
    part("pen_ink", lambda bm: _cyl(bm, .00125, .00125, -L + .018, .025, 16), ink, root)
    part("pen_plug", lambda bm: (_cyl(bm, .0036, .0036, L - .006, L - .001, 20), _cyl(bm, .0046, .0046, L - .0022, L, 20)), blue, root)
    part("pen_cone", lambda bm: _cyl(bm, .0041, .0012, -L + .004, -L + .017, 20), white, root)
    part("pen_tip", lambda bm: _cyl(bm, .0011, .00035, -L, -L + .0042, 16), brass, root)
    return root


def wood_grain(m, base="#c08a56", dark="#93623a"):
    m.use_nodes = True
    nt = m.node_tree
    b = C.bsdf_of(m)
    for l in list(b.inputs["Base Color"].links) + list(b.inputs["Normal"].links):
        nt.links.remove(l)
    t = C.NT(m)
    tc = t.n("ShaderNodeTexCoord")
    mp = t.n("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.2, 150.0, 150.0)
    t.ln(tc.outputs["Object"], mp.inputs["Vector"])
    wave = t.n("ShaderNodeTexWave", wave_type='BANDS', bands_direction='Y')
    wave.inputs["Scale"].default_value = .5
    wave.inputs["Distortion"].default_value = 14.0
    wave.inputs["Detail"].default_value = 5.0
    t.ln(mp.outputs[0], wave.inputs["Vector"])
    nz = t.n("ShaderNodeTexNoise", in_Scale=3.0, in_Detail=6.0)
    t.ln(mp.outputs[0], nz.inputs["Vector"])
    fac = t.math("ADD", t.math("MULTIPLY", wave.outputs["Fac"], .3), t.math("MULTIPLY", nz.outputs["Fac"], .45))
    col = t.mixc(fac, C.srgb(base), C.srgb(dark))
    t.ln(col, b.inputs["Base Color"])
    bump = t.n("ShaderNodeBump", in_Strength=.08, in_Distance=.002)
    t.ln(fac, bump.inputs["Height"])
    t.ln(bump.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = .55


def penny_material():
    p = bpy.data.objects.get("Penny")
    for m in p.data.materials:
        b = C.bsdf_of(m)
        b.inputs["Metallic"].default_value = 1.0
        b.inputs["Roughness"].default_value = .28
        if not b.inputs["Base Color"].is_linked:
            b.inputs["Base Color"].default_value = (*C.srgb("#c3714a"), 1)
    return p


if __name__ == "__main__":
    pen()
    penny_material()
