"""MPFB people for the penny short (adapted from the story-short-3d skill's characters.py for MPFB in Blender 5.3).
make("Walker", ...) builds one game_engine-rigged human in collection CH_<name>, feet on z=0, facing -Y, with face shape keys."""
import bpy, os, gzip, math, sys, importlib
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
importlib.reload(C)

MPFB = "bl_ext.user_default.mpfb"
UNITS = os.path.expanduser("~/Library/Application Support/Blender/5.3/extensions/user_default/mpfb/data/targets/expression/units/")


def _imp(path):
    return importlib.import_module(f"{MPFB}.{path}")


def recolor(obj, tint, detail=.6, rough=.8):
    """Base colour = tint x (texture luminance / mean), so fabric detail stays but the colour is ours."""
    for slot in obj.material_slots:
        m = slot.material
        if m is None:
            continue
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf is None or not bsdf.inputs["Base Color"].is_linked:
            if bsdf is not None:
                bsdf.inputs["Base Color"].default_value = (*tint, 1)
            continue
        src = bsdf.inputs["Base Color"].links[0].from_socket
        tex = next((n for n in nt.nodes if n.type == 'TEX_IMAGE'), None)
        mean = .5
        if tex is not None and tex.image is not None:
            px = np.empty(len(tex.image.pixels), np.float32)
            tex.image.pixels.foreach_get(px)
            px = px.reshape(-1, 4)[::11]
            lum = px[:, :3] @ np.array([.2126, .7152, .0722], np.float32)
            w = px[:, 3] > .5
            mean = max(float(lum[w].mean()) if w.any() else float(lum.mean()), .05)
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        gain = nt.nodes.new("ShaderNodeMath")
        gain.operation = 'MULTIPLY_ADD'
        gain.inputs[1].default_value, gain.inputs[2].default_value = detail / mean, 1 - detail
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = 'RGBA', 'MULTIPLY'
        mix.inputs["Factor"].default_value = 1
        nt.links.new(src, bw.inputs[0])
        nt.links.new(bw.outputs[0], gain.inputs[0])
        nt.links.new(gain.outputs[0], mix.inputs["B"])
        mix.inputs["A"].default_value = (*tint, 1)
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough


FACE_KEYS = {
    "open": {"mouth-open": 1}, "smile": {"mouth-corner-puller": 1}, "frown": {"mouth-depression": 1},
    "press": {"mouth-compression": 1},
    "brow_up": {"eyebrows-left-up": 1, "eyebrows-right-up": 1},
    "brow_dn": {"eyebrows-left-down": 1, "eyebrows-right-down": 1},
    "brow_in": {"eyebrows-left-inner-up": 1, "eyebrows-right-inner-up": 1},
    "wide_eyes": {"eye-left-opened-up": 1, "eye-right-opened-up": 1},
    "squint": {"eye-left-slit": 1, "eye-right-slit": 1},
    "blink": {"eye-left-closure": 1, "eye-right-closure": 1},
}


def _unit(race, name, n, scale):
    d = np.zeros((n, 3), np.float32)
    for line in gzip.open(f"{UNITS}{race}/{name}.target.gz", "rt"):
        p = line.split()
        if p and not p[0].startswith("#") and int(p[0]) < n:
            d[int(p[0])] = (float(p[1]), -float(p[3]), float(p[2]))
    return d * scale


def _basis(me):
    a = np.empty(len(me.vertices) * 3, np.float32)
    me.shape_keys.reference_key.data.foreach_get("co", a)
    return a.reshape(-1, 3)


def _coords(me):
    a = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def _add_key(obj, name, delta):
    if obj.data.shape_keys is None:
        obj.shape_key_add(name="Basis", from_mix=False)
    kb = obj.shape_key_add(name=name, from_mix=False)
    kb.slider_max, kb.value = 2.0, 0.0
    kb.data.foreach_set("co", (_basis(obj.data) + delta).ravel())


def face_keys(body, parts, race):
    from mathutils import kdtree
    G = _imp("entities.objectproperties").GeneralObjectProperties
    sc = G.get_value("scale_factor", entity_reference=body)
    n = len(body.data.vertices)
    ref = _basis(body.data)
    mix = ref.copy()
    for kb in body.data.shape_keys.key_blocks[1:]:
        if kb.value:
            mix += kb.value * (np.array([v.co[:] for v in kb.data], np.float32) - ref)
    deltas = {}
    for key, units in FACE_KEYS.items():
        deltas[key] = sum(w * _unit(race, u, n, sc) for u, w in units.items())
        _add_key(body, key, deltas[key])
    tree = kdtree.KDTree(n)
    for i, co in enumerate(mix):
        tree.insert(co, i)
    tree.balance()
    Mb = np.array(body.matrix_world.inverted())
    for o in parts:
        M = Mb @ np.array(o.matrix_world)
        co = _coords(o.data) @ M[:3, :3].T + M[:3, 3]
        bind = []
        for c in co:
            hit = tree.find_n(c, 4)
            w = np.array([1 / (d * d + 1e-8) for _, _, d in hit])
            bind.append(([i for _, i, _ in hit], w / w.sum()))
        R = np.linalg.inv(M[:3, :3])
        for key, d in deltas.items():
            pd = np.array([(d[i] * w[:, None]).sum(0) for i, w in bind], np.float32) @ R.T
            if np.abs(pd).max() > 1e-5:
                _add_key(o, key, pd)


def bake_body(body):
    import bmesh
    me = body.data
    ref = _basis(me)
    mix = ref.copy()
    kbs = me.shape_keys.key_blocks
    for kb in kbs[1:]:
        if kb.value:
            mix += kb.value * (np.array([v.co[:] for v in kb.data], np.float32) - ref)
    for kb in kbs[1:]:
        if kb.name in FACE_KEYS:
            kb.data.foreach_set("co", (np.array([v.co[:] for v in kb.data], np.float32) + mix - ref).ravel())
    kbs[0].data.foreach_set("co", mix.ravel())
    me.vertices.foreach_set("co", mix.ravel())
    for kb in list(kbs[1:]):
        if kb.name not in FACE_KEYS:
            body.shape_key_remove(kb)
    bm = bmesh.new()
    bm.from_mesh(me)
    gi = body.vertex_groups["body"].index
    dl = bm.verts.layers.deform.active
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if gi not in v[dl]], context='VERTS')
    bm.to_mesh(me)
    bm.free()


def make(name, skin="young_caucasian_male", hair="short02", hair_col=(.07, .045, .03), clothes=(), age=.45,
         weight=.5, muscle=.55, height=1.8, gender=1.0, subdiv=1):
    """clothes: [(asset, tint or None), ...]."""
    HS = _imp("services.humanservice").HumanService
    old = bpy.data.collections.get("CH_" + name)
    if old:
        for o in list(old.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    info = HS._create_default_human_info_dict()
    info["phenotype"].update(gender=gender, age=age, weight=weight, muscle=muscle, height=.5)
    info.update(name=name, rig="game_engine", eyes="high-poly/high-poly.mhclo", eyebrows="eyebrow001/eyebrow001.mhclo",
                eyelashes="eyelashes01/eyelashes01.mhclo", teeth="teeth_base/teeth_base.mhclo", tongue="tongue01/tongue01.mhclo",
                hair=f"{hair}/{hair}.mhclo", skin_mhmat=f"{skin}/{skin}.mhmat", skin_material_type="ENHANCED_SSS",
                clothes=[f"{n}/{n}.mhclo" for n, _ in clothes])
    st = HS.get_default_deserialization_settings()
    st["subdiv_levels"] = 0
    body = HS.deserialize_from_dict(info, st)
    arm = body.parent
    kids = [o for o in bpy.data.objects if o.parent == arm]
    by_src = {o.name.split(".", 1)[1] if "." in o.name else o.name: o for o in kids}
    for k, o in by_src.items():
        if k.startswith(hair):
            recolor(o, hair_col, .5, .55)
        for cn, tint in clothes:
            if tint is not None and (k.startswith(cn) or cn.startswith(k)):
                recolor(o, tint)
        if k.startswith("teeth"):
            for slot in o.material_slots:
                b = next(n for n in slot.material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
                for l in list(b.inputs["Base Color"].links):
                    slot.material.node_tree.links.remove(l)
                b.inputs["Base Color"].default_value = (.85, .8, .7, 1)
    face = [o for k, o in by_src.items() if k.startswith(("eyebrow", "eyelash", "teeth", "tongue"))]
    face_keys(body, face, "caucasian" if "caucasian" in skin else "african" if "african" in skin else "asian")
    bake_body(body)
    if subdiv:
        for o in kids:
            if o.type == 'MESH' and (o is body or "." in o.name and o.name.split(".", 1)[1].startswith(tuple(c for c, _ in clothes))):
                m = o.modifiers.new("subd", "SUBSURF")
                m.levels, m.render_levels = 0, subdiv
                idx = list(o.modifiers).index(m)
                if idx > 0:   # after the armature, before nothing else
                    pass
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    def zs(o):
        e = o.evaluated_get(dg)
        return [(e.matrix_world @ v.co).z for v in e.data.vertices]
    top = max(zs(body))
    arm.scale = (height / top,) * 3
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    arm.location.z -= min(min(zs(o)) for o in kids if o.type == 'MESH')
    col = bpy.data.collections.new("CH_" + name)
    C.col("People").children.link(col)
    for o in [arm] + kids:
        for uc in list(o.users_collection):
            uc.objects.unlink(o)
        col.objects.link(o)
    arm.name = name
    print("built", name, "faces", sum(len(o.data.polygons) for o in kids if o.type == 'MESH'), "scale", round(height / top, 3))
    return arm
