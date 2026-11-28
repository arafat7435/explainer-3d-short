"""Shared helpers for the penny short. Units are metres, Z up, the hero facade is the plane y=0 facing -Y."""
import os
import math
import bpy
from mathutils import Vector, Euler, Quaternion, Matrix

FPS = 30
END = 960
ROOT = os.environ.get("SHORT_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# world layout
ROOF = 405.0            # roof slab of the hero tower
PARAPET = 1.1           # parapet height above the roof
DROP_X, DROP_Y = 0.0, -0.6   # the vertical line the coin falls along
BENCH_X = 1.45          # bench centre (the pen lands here)


def col(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def clear_collection(name):
    c = bpy.data.collections.get(name)
    if c is None:
        return
    for o in list(c.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for ch in list(c.children_recursive):
        bpy.data.collections.remove(ch)


def link(o, c):
    for uc in list(o.users_collection):
        uc.objects.unlink(o)
    c.objects.link(o)
    return o


def box(name, size, loc, c, mat=None, bevel=0.0):
    """Axis-aligned box with real vertex coordinates (scale applied), so object-space textures are in metres."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    c.objects.link(o)
    if mat:
        me.materials.append(mat)
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width, m.segments, m.limit_method = bevel, 2, 'ANGLE'
        me.shade_smooth()
        try:
            me.set_sharp_from_angle(angle=math.radians(35))
        except Exception:
            pass
    return o


def bsdf_of(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def pmat(name, color, rough=0.5, metal=0.0, spec=0.5, emit=None, emit_strength=0.0, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = bsdf_of(m)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def srgb(h):
    """'#rrggbb' -> linear RGB tuple."""
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


class NT:
    """Tiny node-tree builder."""
    def __init__(self, m):
        self.m, self.nt = m, m.node_tree
        self.x = -1200

    def n(self, kind, **kw):
        node = self.nt.nodes.new(kind)
        node.location = (self.x, 0)
        self.x += 160
        for k, v in kw.items():
            if k.startswith("in_"):
                node.inputs[int(k[3:]) if k[3:].isdigit() else k[3:]].default_value = v
            else:
                setattr(node, k, v)
        return node

    def ln(self, a, b):
        self.nt.links.new(a, b)

    def math(self, op, a, b=None, clamp=False):
        node = self.n("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                node.inputs[i].default_value = v
            else:
                self.ln(v, node.inputs[i])
        return node.outputs[0]

    def mixc(self, fac, a, b):
        node = self.n("ShaderNodeMix", data_type='RGBA')
        for sock, v in (("Factor", fac), ("A", a), ("B", b)):
            s = node.inputs[sock] if sock == "Factor" else [i for i in node.inputs if i.name == sock and i.type == 'RGBA'][0]
            if isinstance(v, (int, float)):
                s.default_value = v
            elif isinstance(v, tuple):
                s.default_value = (*v, 1) if len(v) == 3 else v
            else:
                self.ln(v, s)
        return [o for o in node.outputs if o.type == 'RGBA'][0]


# ---------------- motion helpers ----------------
def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def smoother(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * t * (t * (t * 6 - 15) + 10)


def ease_in(t, p=2.0):
    t = min(max(t, 0.0), 1.0)
    return t ** p


def ease_out(t, p=2.0):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** p


def lerp(a, b, t):
    return a + (b - a) * t


def vlerp(a, b, t):
    return Vector(a).lerp(Vector(b), t)


def ramp(f, f0, f1):
    return 0.0 if f <= f0 else 1.0 if f >= f1 else (f - f0) / (f1 - f0)


def key_all(obj, paths, frame):
    for p in paths:
        obj.keyframe_insert(p, frame=frame)


def set_linear(obj):
    """Make every key on obj linear (per-frame baked motion must not get Bezier overshoot)."""
    ad = obj.animation_data
    if not ad or not ad.action:
        return
    for fc in fcurves(ad.action):
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'


def fcurves(action):
    try:
        return list(action.fcurves)
    except Exception:
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    out.extend(bag.fcurves)
        return out


def look_quat(eye, target, roll=0.0):
    d = (Vector(target) - Vector(eye)).normalized()
    q = d.to_track_quat('-Z', 'Y')
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    return q
