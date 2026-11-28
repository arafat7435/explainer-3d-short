"""All animation for 'Can A Coin Dropped From A Skyscraper Kill You?' timed to Liam's voice (frames at 30 fps).

Shots (final-film frames, cut frame = first frame of the next shot):
  S1A   0-76    hand drops the penny, camera dives after it
  S1B  76-173   street: the penny comes down at a man's head, red glow on 'crack someone's skull'
  S2  173-392   vacuum: sky drains to black, penny falls straight and keeps speeding up (0 -> 200 mph)
  S3  392-693   air: cyan air pushes back, penny flutters, 50 ft line, 25 mph
  S4  693-786   the penny taps the man's head and bounces off, he blinks and looks up
  S5  786-954   a pen falls point first and sticks into a bench
Every shot has its own camera and its own copy of the moving props (collections SH_<shot>), so shots can be rendered
with handles that overlap their neighbours without the props colliding. Motion is keyed on every frame (linear keys),
so the eased curves below are exactly what renders.
"""
import os
import bpy, math, json, random, sys, importlib
from mathutils import Vector, Quaternion, Matrix, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import rigging as R
import framing as F
for m in (C, R, F):
    importlib.reload(m)

FPS = 30
END = 954
H = C.ROOF
HANDLE = 8
SHOTS = {"S1A": (0, 76), "S1B": (76, 173), "S2": (173, 392), "S3": (392, 693), "S4": (693, 786), "S5": (786, END)}
GROUND = 0.14                       # plaza top
WALKER = Vector((2.9, -9.0, GROUND))
BENCH = Vector((-6.0, -14.0, GROUND))
SEAT_Z = GROUND + 0.4675                     # top of the seat slats
OUT = {}                            # data handed to the overlay pass (speed readouts etc.)


# ---------------------------------------------------------------- helpers
def rng_f(s):
    a, b = SHOTS[s]
    return max(0, a - HANDLE), min(END - 1, b + HANDLE)


def shot_col(s):
    return C.col("SH_" + s, C.col("Shots"))


def new_cam(s, lens=24):
    nm = "CAM_" + s
    o = bpy.data.objects.get(nm)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new(nm)
    o = bpy.data.objects.new(nm, cd)
    shot_col(s).objects.link(o)
    cd.lens, cd.clip_start, cd.clip_end = lens, .01, 6000
    cd.sensor_fit = 'AUTO'
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 2.8
    o.rotation_mode = 'QUATERNION'
    return o


def clear_anim(o):
    o.animation_data_clear()
    if getattr(o, "data", None) is not None and hasattr(o.data, "animation_data_clear"):
        try:
            o.data.animation_data_clear()
        except Exception:
            pass


def key_cam(cam, f, eye, look, focus=None, roll=0.0, lens=None):
    cam.location = eye
    cam.rotation_quaternion = C.look_quat(eye, look, roll)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    if focus is not None:
        cam.data.dof.focus_distance = max(.02, focus)
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
    if lens is not None:
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)


def key_obj(o, f, loc, quat=None, scale=None):
    o.location = loc
    o.keyframe_insert("location", frame=f)
    if quat is not None:
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = quat
        o.keyframe_insert("rotation_quaternion", frame=f)
    if scale is not None:
        o.scale = scale
        o.keyframe_insert("scale", frame=f)


def linearize(*objs):
    for o in objs:
        for tgt in (o, getattr(o, "data", None)):
            ad = getattr(tgt, "animation_data", None) if tgt is not None else None
            if ad and ad.action:
                for fc in C.fcurves(ad.action):
                    for k in fc.keyframe_points:
                        k.interpolation = 'LINEAR'


def coin_copy(s, name="Penny"):
    src = bpy.data.objects["Penny"]
    nm = f"Coin_{s}"
    o = bpy.data.objects.get(nm)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
    o = bpy.data.objects.new(nm, src.data)
    shot_col(s).objects.link(o)
    o.rotation_mode = 'QUATERNION'
    return o


def P(curve, t):
    return F_progress(curve, t)


def F_progress(curve, t):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import zd_camera
    return zd_camera.progress(curve, t)


def q_from(axis_x, axis_z):
    x = Vector(axis_x).normalized()
    z = Vector(axis_z)
    z = (z - x * z.dot(x)).normalized()
    y = z.cross(x)
    return Matrix((x, y, z)).transposed().to_quaternion()


def tumble(f, f0, rate, wob=0.0, seed=0.0):
    """Coin orientation: spin about a slowly precessing axis."""
    t = (f - f0) / FPS
    spin = Quaternion(Vector((1, 0, 0)), rate * t)
    prec = Quaternion(Vector((0, 0, 1)), .7 * t + seed)
    tilt = Quaternion(Vector((0, 1, 0)), wob * math.sin(2.1 * t + seed))
    return prec @ tilt @ spin


# ---------------------------------------------------------------- camera smoothing and highlights
def smooth_cam(cam, f0, f1, sigma=3.0, keep=(), rel=None):
    """Gaussian-smooth a per-frame keyed camera (position, view direction, up) to remove any jitter.
    keep: frame ranges left untouched (locked holds)."""
    ad = cam.animation_data
    fcs = {(fc.data_path, fc.array_index): fc for fc in C.fcurves(ad.action)}
    sc = bpy.context.scene
    anchor = []
    for f in range(f0, f1 + 1):
        if rel is not None:
            sc.frame_set(f)
            anchor.append(rel.matrix_world.translation.copy())
        else:
            anchor.append(Vector((0, 0, 0)))
    loc = [Vector([fcs[("location", i)].evaluate(f) for i in range(3)]) - anchor[k] for k, f in enumerate(range(f0, f1 + 1))]
    rot = [Quaternion([fcs[("rotation_quaternion", i)].evaluate(f) for i in range(4)]).normalized() for f in range(f0, f1 + 1)]
    fwd = [q @ Vector((0, 0, -1)) for q in rot]
    up = [q @ Vector((0, 1, 0)) for q in rot]
    r = int(3 * sigma)
    w = [math.exp(-(k / sigma) ** 2 / 2) for k in range(-r, r + 1)]

    def blur(seq):
        out = []
        for i in range(len(seq)):
            acc, ws = Vector((0, 0, 0)), 0.0
            for k in range(-r, r + 1):
                j = min(max(i + k, 0), len(seq) - 1)
                acc += seq[j] * w[k + r]
                ws += w[k + r]
            out.append(acc / ws)
        return out
    L, Fw, U = blur(loc), blur(fwd), blur(up)
    for i, f in enumerate(range(f0, f1 + 1)):
        if any(a <= f <= b for a, b in keep):
            continue
        z = -Fw[i].normalized()
        x = U[i].cross(z).normalized()
        y = z.cross(x)
        cam.location = L[i] + anchor[i]
        cam.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
    linearize(cam)


def highlight(objs, f_on, f_off, scale, shot):
    import fx
    importlib.reload(fx)
    fx.glow(bpy.context.scene, objs, f_on, f_off, scale=scale, collection=shot_col(shot))


# ---------------------------------------------------------------- materials for effects
def glow_mat(name, colour, strength):
    """Soft glowing blob: bright where the surface faces the camera, fading to nothing at the silhouette."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    t = C.NT(m)
    lw = t.n("ShaderNodeLayerWeight", in_Blend=.5)
    fall = t.math("POWER", t.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 2.2)
    amt = t.n("ShaderNodeValue")
    amt.name = amt.label = "amount"
    amt.outputs[0].default_value = 1.0
    fac = t.math("MULTIPLY", fall, amt.outputs[0])
    em = t.n("ShaderNodeEmission", in_Strength=strength)
    em.inputs["Color"].default_value = (*colour, 1)
    tr = t.n("ShaderNodeBsdfTransparent")
    mix = t.n("ShaderNodeMixShader")
    t.ln(fac, mix.inputs[0])
    t.ln(tr.outputs[0], mix.inputs[1])
    t.ln(em.outputs[0], mix.inputs[2])
    out = t.n("ShaderNodeOutputMaterial")
    t.ln(mix.outputs[0], out.inputs[0])
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    m.use_transparency_overlap = True if hasattr(m, "use_transparency_overlap") else None
    return m


def flat_emit(name, colour, strength, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    t = C.NT(m)
    em = t.n("ShaderNodeEmission", in_Strength=strength)
    em.inputs["Color"].default_value = (*colour, 1)
    tr = t.n("ShaderNodeBsdfTransparent")
    a = t.n("ShaderNodeValue")
    a.name = a.label = "alpha"
    a.outputs[0].default_value = alpha
    mix = t.n("ShaderNodeMixShader")
    t.ln(a.outputs[0], mix.inputs[0])
    t.ln(tr.outputs[0], mix.inputs[1])
    t.ln(em.outputs[0], mix.inputs[2])
    out = t.n("ShaderNodeOutputMaterial")
    t.ln(mix.outputs[0], out.inputs[0])
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    return m


def key_node_value(mat, node_name, f, v):
    n = mat.node_tree.nodes[node_name]
    n.outputs[0].default_value = v
    n.outputs[0].keyframe_insert("default_value", frame=f)


# ---------------------------------------------------------------- props on the plaza
def bench():
    c = C.col("Props")
    for o in list(c.objects):
        if o.name.startswith("bench_"):
            bpy.data.objects.remove(o, do_unlink=True)
    wood = bpy.data.materials.get("bench_wood") or C.pmat("bench_wood", C.srgb("#8a5a36"), rough=.55)
    steel = bpy.data.materials.get("bench_steel") or C.pmat("bench_steel", C.srgb("#3a3d42"), rough=.4, metal=.9)
    L = 1.8
    for i, (y, z) in enumerate(((-.17, .44), (-.06, .45), (.05, .45), (.16, .44))):
        C.box(f"bench_seat_{i}", (L, .1, .035), BENCH + Vector((0, y, z)), c, wood, bevel=.008)
    for i, z in enumerate((.62, .74, .86)):
        C.box(f"bench_back_{i}", (L, .035, .1), BENCH + Vector((0, .24, z)), c, wood, bevel=.008)
    for x in (-L / 2 + .15, L / 2 - .15):
        C.box(f"bench_leg_f_{x}", (.05, .05, .42), BENCH + Vector((x, -.15, .21)), c, steel, bevel=.006)
        C.box(f"bench_leg_b_{x}", (.05, .05, .9), BENCH + Vector((x, .22, .45)), c, steel, bevel=.006)
        C.box(f"bench_rail_{x}", (.05, .42, .04), BENCH + Vector((x, .03, .41)), c, steel, bevel=.006)


def phone():
    c = C.col("Props")
    o = bpy.data.objects.get("Phone")
    if o:
        for k in [o] + list(o.children):
            bpy.data.objects.remove(k, do_unlink=True)
    body = C.box("Phone", (.075, .155, .008), (0, 0, 0), c, C.pmat("phone_body", C.srgb("#1b1c1f"), rough=.3, metal=.6), bevel=.003)
    scr = C.box("Phone_screen", (.068, .146, .001), (0, 0, .0042), c,
                C.pmat("phone_screen", C.srgb("#0d1b2a"), rough=.05, emit=C.srgb("#7fb6ff"), emit_strength=1.2))
    scr.parent = body
    return body


# ---------------------------------------------------------------- characters
def pose_walker():
    rig = bpy.data.objects["Walker"]
    clear_anim(rig)
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Quaternion()
        for c in list(pb.constraints):
            pb.constraints.remove(c)
    if "z0" not in rig:
        rig["z0"] = rig.location.z            # sole offset from people.make
    rig.location = WALKER + Vector((0, 0, rig["z0"]))
    rig.rotation_mode = 'XYZ'
    rig.rotation_euler = (0, 0, math.radians(-12))
    bpy.context.view_layer.update()
    ph = phone()
    M = rig.matrix_world
    chest = M @ Vector((0, -.34, 1.16))
    ph.location = chest
    ph.rotation_mode = 'QUATERNION'
    fwd = (M.to_3x3() @ Vector((0, -1, 0))).normalized()
    ph.rotation_quaternion = q_from(M.to_3x3() @ Vector((1, 0, 0)), (Vector((0, 0, 1)) * .62 - fwd * .78))
    ph.parent = None
    for side, dx in (("r", -.045), ("l", .045)):
        t = R.empty(f"Walker_wrist_{side}", chest + (M.to_3x3() @ Vector((dx * 1.75, .095, -.045 if side == 'l' else -.025))))
        p = R.empty(f"Walker_elbow_{side}", M @ Vector((dx * 9, .25, .95)))
        R.ik_arm(rig, side, t, p, pole_angle=-90 if side == "r" else -90)
        hr = R.empty(f"Walker_hand_{side}", t.location.copy())
        side_out = M.to_3x3() @ Vector((-1 if side == "r" else 1, 0, 0))
        hr.rotation_quaternion = R.hand_world_quat(rig, side, fingers_dir=(fwd * .55 + Vector((0, 0, .55)) - side_out * .35),
                                                   palm_normal=-side_out * .8 + Vector((0, 0, .5)))
        R.hand_follow(rig, side, hr)
        R.curl(rig, side, 0, {"index": (.35, .4, .2), "middle": (.4, .45, .25), "ring": (.45, .5, .3), "pinky": (.5, .5, .3)},
               thumb=(.1, .2, .1, .2))
    # head down at the phone, shoulders relaxed; subtle breathing keyed later
    R.bone_offset(rig, "neck_01", 0, x=.38)
    R.bone_offset(rig, "head", 0, x=.12)
    R.bone_offset(rig, "spine_03", 0, x=.06)
    for s in ("l", "r"):
        R.bone_offset(rig, f"thigh_{s}", 0, z=(.05 if s == "l" else -.05))
    return rig, ph


def shape(obj_prefix, key, f, v):
    for o in bpy.data.objects:
        if o.name.startswith(obj_prefix) and o.type == 'MESH' and o.data.shape_keys and key in o.data.shape_keys.key_blocks:
            kb = o.data.shape_keys.key_blocks[key]
            kb.value = v
            kb.keyframe_insert("value", frame=f)


def walker_life(rig):
    # breathing + tiny sway across the whole film (spine_02, every 6 frames, smooth)
    for f in range(0, END + 1, 6):
        t = f / FPS
        R.bone_offset(rig, "spine_02", f, x=.012 * math.sin(2 * math.pi * t / 3.6), y=.01 * math.sin(t * .7))
    # blinks: idle ones, plus the reaction in S4
    for f0 in (40, 128, 236, 330, 455, 560, 640):
        for d, v in ((0, 0), (2, 1), (5, 0)):
            shape("Walker.", "blink", f0 + d, v)
    # S4 reaction: penny taps at 727 -> wince 728-736, look up 742-772, puzzled brows and a slightly open mouth
    FACE = ("blink", "squint", "brow_up", "brow_in", "open", "wide_eyes", "frown", "press")
    s1b = [(0, {}), (100, {}), (112, dict(brow_up=.6, wide_eyes=.4)), (124, dict(brow_up=1.3, brow_in=1.1, wide_eyes=1.2, open=.3, frown=.3)),
           (140, dict(brow_up=1.6, brow_in=1.5, wide_eyes=1.5, open=.45, frown=.5)), (178, dict(brow_up=1.6, brow_in=1.5, wide_eyes=1.5, open=.45, frown=.5)),
           (210, {}), (700, {})]
    for f, d in s1b:
        for k in FACE:
            shape("Walker.", k, f, d.get(k, 0))
    seq = [(727, dict(blink=0, squint=0)), (729, dict(blink=1, squint=1.0, brow_in=.8, press=.8)), (737, dict(blink=.3, squint=.9, brow_in=1.0, press=.6)),
           (743, dict(blink=0, squint=.3, brow_in=1.0)), (758, dict(brow_up=1.5, brow_in=.5, open=.1, squint=.3)),
           (790, dict(brow_up=1.5, brow_in=.5, open=.1, squint=.3)), (850, dict(brow_up=.8, brow_in=.6, open=.1))]
    for f, d in seq:
        for k in FACE:
            shape("Walker.", k, f, d.get(k, 0))
    # head: flinch down 3 deg at the tap, then lift to look up (neck carries most of it)
    for f, nx, hx in ((0, .38, .12), (98, .38, .12), (106, .30, .06), (122, -.10, -.16), (128, -.14, -.19), (176, -.13, -.18),
                      (215, .38, .12), (726, .38, .12), (730, .47, .17), (738, .40, .12), (745, .28, .05), (764, -.06, -.17), (770, -.09, -.2), (790, -.08, -.2)):
        R.bone_offset(rig, "neck_01", f, x=nx)
        R.bone_offset(rig, "head", f, x=hx)


PINCH = dict(i1=.3, i2=.9, t1=.2, ts=.1, t2=.6)
CURLS = {"middle": (1.0, 1.1, .7), "ring": (1.15, 1.15, .75), "pinky": (1.25, 1.2, .8)}


def dropper_release():
    """Pinch pose (fixed numbers, so rebuilds never drift), release at f11-17. Returns the coin's hold position/rotation."""
    rig = bpy.data.objects["Dropper"]
    X, Z = Vector((1, 0, 0)), Vector((0, 0, 1))
    clear_anim(rig)
    w = bpy.data.objects["Dropper_wristT"]
    w.animation_data_clear()
    base = Vector((-0.06, -0.22, H + 1.5))
    w.location = base
    hr = bpy.data.objects["Dropper_handRot"]
    hr.rotation_quaternion = R.hand_world_quat(rig, "r", fingers_dir=(0.15, -1, -0.2), palm_normal=(1, 0, 0.15))
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    for n, a in (("spine_01", .18), ("spine_02", .22), ("spine_03", .2)):
        R.bone_offset(rig, n, 0, x=a)
    R.bone_offset(rig, "neck_01", 0, x=.35)
    p = PINCH
    hold = {"index_01_r": Quaternion(X, p["i1"]), "index_02_r": Quaternion(X, p["i2"]), "index_03_r": Quaternion(X, p["i2"] * .5),
            "thumb_01_r": Quaternion(Z, p["ts"]) @ Quaternion(X, p["t1"]), "thumb_02_r": Quaternion(X, p["t2"]),
            "thumb_03_r": Quaternion(X, p["t2"] * .7)}
    for fn, a in CURLS.items():
        for i, ang in enumerate(a, 1):
            pb = rig.pose.bones[f"{fn}_0{i}_r"]
            pb.rotation_quaternion = Quaternion(X, ang)
            pb.keyframe_insert("rotation_quaternion", frame=0)
    for b, q in hold.items():
        pb = rig.pose.bones[b]
        pb.rotation_quaternion = q
        pb.keyframe_insert("rotation_quaternion", frame=0)
        pb.keyframe_insert("rotation_quaternion", frame=11)
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    tip = lambda n: rig.matrix_world @ rig.pose.bones[n].tail
    a, b = tip("thumb_03_r"), tip("index_03_r")
    mid, ax = (a + b) / 2, (b - a).normalized()
    palm = rig.matrix_world @ rig.pose.bones["middle_01_r"].head
    out = mid - palm
    out = (out - ax * out.dot(ax)).normalized()
    coin_loc = mid + out * .0035
    coin_rot = q_from(out, ax)                    # coin face normal along the thumb-index axis
    for b, q in hold.items():
        pb = rig.pose.bones[b]
        if b.startswith("index"):
            pb.rotation_quaternion = Quaternion(X, .08)
        elif b == "thumb_01_r":
            pb.rotation_quaternion = Quaternion(Z, -.35) @ Quaternion(X, -.2)
        else:
            pb.rotation_quaternion = Quaternion(X, .05)
        pb.keyframe_insert("rotation_quaternion", frame=17)
    for f, dz in ((0, 0), (8, .012), (14, .004), (30, -.02), (76, -.025)):
        w.location = base + Vector((0, 0, dz))
        w.keyframe_insert("location", frame=f)
    bpy.context.scene.frame_set(0)
    return coin_loc, coin_rot


# ---------------------------------------------------------------- shots
def s1a(coin_start, coin_rot):
    s = "S1A"
    cam = new_cam(s, 24)
    coin = coin_copy(s)
    f0, f1 = rng_f(s)
    release = 14
    g = 9.81
    pos = {}
    for f in range(f0, f1 + 1):
        if f <= release:
            p, q = coin_start.copy(), coin_rot.copy()
        else:
            t = (f - release) / FPS
            gg = g if f < 52 else g + (f - 52) * 2.2          # speeds up into the transition
            p = coin_start + Vector((.04 * t, -.05 * t, -.5 * gg * t * t))
            q = coin_rot @ Quaternion(Vector((1, .3, 0)).normalized(), 9.0 * t * min(1, t * 2.5))
        pos[f] = p
        key_obj(coin, f, p, q)
    # camera: hook push-in (0-14), then follows the coin down, ending in a fast dive
    eye0 = coin_start + Vector((.11, -.15, .21))
    for f in range(f0, f1 + 1):
        c = pos[f]
        if f <= release:
            k = C.smooth(f / release)
            eye = eye0.lerp(coin_start + Vector((.10, -.13, .19)), k)
            look = coin_start + Vector((-.03, -.06, -.13))
            F.frame_point(cam, eye, coin_start, u=.5, v=.74 - .03 * k)
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_quaternion", frame=f)
            cam.data.dof.focus_distance = (eye - coin_start).length
            cam.data.dof.keyframe_insert("focus_distance", frame=f)
            continue
        k = C.smoother(C.ramp(f, release, release + 22))
        off = Vector((.10, -.13, .19)).lerp(Vector((.09, .12, .16)), k)
        lag = (1 - k) * (coin_start - c) * .85               # camera hangs back for a beat, then catches the coin
        eye = c + off + lag
        F.frame_point(cam, eye, c, u=.5, v=.71 - .07 * k, iters=12)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cam.data.dof.focus_distance = (eye - c).length
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
    cam.data.dof.aperture_fstop = 4.5
    linearize(cam, coin)
    return cam


def crown_at(f):
    """Highest point of the Walker's hair at frame f (where a falling coin would land)."""
    sc = bpy.context.scene
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    hair = next(o for o in bpy.data.objects if o.name.startswith("Walker.short"))
    e = hair.evaluated_get(dg)
    pts = [e.matrix_world @ v.co for v in e.data.vertices]
    top = max(pts, key=lambda p: p.z)
    near = [p for p in pts if p.z > top.z - .012]
    c = sum(near, Vector()) / len(near)
    return c


def s1b(rig):
    s = "S1B"
    cam = new_cam(s, 22)
    coin = coin_copy(s)
    coin.scale = (2.6, 2.6, 2.6)
    glow = bpy.data.objects.get("SkullGlow")
    if glow:
        bpy.data.objects.remove(glow, do_unlink=True)
    crown = crown_at(140)
    f0, f1 = rng_f(s)
    # penny comes down from 7 m, decelerating into a freeze 10 cm above his upturned forehead at 'crack' (136)
    top, stop = crown + Vector((.15, -.08, 2.6)), crown + Vector((.0, -.03, .10))
    cam_side = (Vector((.28, -.42, -.20)) - Vector((0, -.03, .10))).normalized()
    face_cam = q_from(cam_side.cross(Vector((0, 0, 1))), cam_side)
    for f in range(f0, f1 + 1):
        k = C.ease_out(C.ramp(f, 66, 138), 2.6)
        p = top.lerp(stop, k)
        slow = 1 - k * .93
        q = tumble(f, 60, 7.0 * slow + .4, .5, 1.3)
        q = q.slerp(face_cam, C.smooth(C.ramp(f, 112, 138)))
        key_obj(coin, f, p, q)
    # red glow on the scalp
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=crown + Vector((0, .01, -.02)))
    glow = bpy.context.active_object
    glow.name = "SkullGlow"
    C.link(glow, shot_col(s))
    glow.location = crown + Vector((0, -.012, -.014))
    glow.scale = (.042, .042, .02)
    gm = glow_mat("skull_glow", C.srgb("#ff2414"), 8.0)
    glow.data.materials.append(gm)
    glow.data.shade_smooth()
    for f, v in ((f0, 0), (136, 0), (146, 1), (152, .7), (158, 1), (164, .75), (f1, .9)):
        key_node_value(gm, "amount", f, v)
    # camera: low angle in front of him, tower rising behind; slow push, locked from 140
    for f in range(f0, f1 + 1):
        k = P("dive", C.ramp(f, f0, 140))
        orbit = math.radians(-14 + 20 * C.smooth(C.ramp(f, f0, f1)))
        off = Vector((1.0, -1.55, -.65)).lerp(Vector((.30, -.44, -.22)), k)
        off = Matrix.Rotation(orbit, 3, 'Z') @ off
        eye = crown + off
        look = crown + Vector((0, 0, 1.6)).lerp(Vector((0, -.02, .02)), C.smooth(C.ramp(f, f0, 138)))
        cam.location = eye
        key_cam(cam, f, eye, look, focus=(eye - crown).length)
    cam.data.dof.aperture_fstop = 2.0
    linearize(cam, coin)
    return cam


def s2():
    """'Without air': the coin hangs over the city, then falls faster and faster. The camera falls with it, so the coin
    stays big in frame while the city rushes up (sky stays the same blue; the speed is told by motion, not text)."""
    s = "S2"
    cam = new_cam(s, 26)
    coin = coin_copy(s)
    f0, f1 = rng_f(s)
    start = Vector((.0, -.6, H + 1.3))
    fall0 = 246
    a = 21.0                                     # falls ~250 m by the cut, staying well above the rooftops
    world = bpy.data.worlds["Sky"]
    world.animation_data_clear()
    world.node_tree.animation_data_clear()
    world.node_tree.nodes["vacuum"].outputs[0].default_value = 0.0
    pos = {}
    for f in range(f0, f1 + 1):
        t = max(0, (f - fall0) / FPS)
        pos[f] = start + Vector((0, 0, -.5 * a * t * t))
        wob = .12 * C.smooth(C.ramp(f, fall0, fall0 + 30))
        q = (Quaternion(Vector((0, 0, 1)), .25 * (f - f0) / FPS) @ q_from((1, 0, 0), (0, .6, .8))
             @ Quaternion(Vector((1, 0, 0)), wob * math.sin((f - f0) * .35)))
        key_obj(coin, f, pos[f], q)
    for f in range(f0, f1 + 1):
        c = pos[f]
        if f < fall0:
            k = C.smooth(C.ramp(f, f0, fall0))
            ang = math.radians(-28 + 50 * k)
            r = .19 - .03 * k
            eye = c + Vector((math.sin(ang) * r, math.cos(ang) * r, .03 + .015 * k))
            v = .56
        else:
            # rise above the coin and tip down so the city below fills the frame and rushes up toward the lens
            k = C.smoother(C.ramp(f, fall0, fall0 + 40))
            ang = math.radians(22 + 25 * k)
            r = .16 - .05 * k
            eye = c + Vector((math.sin(ang) * r, math.cos(ang) * r, .045 + .075 * k))
            v = .56 + .04 * k
        F.frame_point(cam, eye, c, u=.5, v=v)
        amp = math.radians(.9) * C.smooth(C.ramp(f, 285, 380))     # buffeting grows with speed
        t = f / FPS
        shake = (Quaternion(Vector((1, 0, 0)), amp * (math.sin(t * 23.1) + .6 * math.sin(t * 37.7 + 1.3)))
                 @ Quaternion(Vector((0, 1, 0)), amp * (math.sin(t * 29.3 + .7) + .5 * math.sin(t * 41.9))))
        cam.rotation_quaternion = cam.rotation_quaternion @ shake
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cam.data.dof.focus_distance = (eye - c).length
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
    cam.data.dof.aperture_fstop = 5.6
    linearize(cam, coin)
    return cam


def air_fx(s, follow):
    """Air flowing up past the falling coin: short cyan dashes on 14 stream lines that bulge around the coin's rim."""
    col = shot_col(s)
    for o in list(col.objects):
        if o.name.startswith(("air_", "ring_")):
            bpy.data.objects.remove(o, do_unlink=True)
    mat = flat_emit("air_streak", C.srgb("#62f2ff"), 5.0, .75)
    rnd = random.Random(5)
    dashes = []
    n = 0
    for i in range(14):
        ang = 2 * math.pi * i / 14 + rnd.uniform(-.15, .15)
        r0 = rnd.uniform(.004, .016)
        sp = rnd.uniform(.045, .06)
        for j in range(3):
            bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=.00035, depth=.024, location=(0, 0, 0))
            o = bpy.context.active_object
            o.name = f"air_{n}"
            n += 1
            C.link(o, col)
            o.data.materials.append(mat)
            o.rotation_mode = 'QUATERNION'
            dashes.append((o, ang, r0, (j / 3 + rnd.uniform(0, .1)) % 1.0, sp))
    f0, f1 = rng_f(s)
    for f in range(f0, f1 + 1):
        c, strength = follow[f]
        for o, ang, r0, ph, sp in dashes:
            u = (ph + (f - f0) * sp) % 1.0
            z = -.15 + .30 * u
            bump = .016 * math.exp(-(z / .022) ** 2)
            r = .016 + r0 + bump
            dr = .016 * math.exp(-(z / .022) ** 2) * (-2 * z / .022 ** 2)
            d = Vector((math.cos(ang), math.sin(ang), 0))
            o.location = c + d * r + Vector((0, 0, z))
            tan = (d * dr + Vector((0, 0, 1))).normalized()
            o.rotation_quaternion = tan.to_track_quat('Z', 'X')
            fade = strength * math.sin(math.pi * u) ** .7
            o.scale = (max(.001, fade), max(.001, fade), max(.001, fade))
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_quaternion", frame=f)
            o.keyframe_insert("scale", frame=f)
    for o, *_ in dashes:
        linearize(o)


def s3():
    s = "S3"
    cam = new_cam(s, 26)
    coin = coin_copy(s)
    f0, f1 = rng_f(s)
    start = Vector((.0, -.6, H + 1.3))
    line_z = H + 1.3 - 15.24
    def zf(f):
        t0, tl = 392, 577
        if f <= t0:
            return start.z
        if f <= tl:
            u = (f - t0) / (tl - t0)
            return start.z - 15.24 * (u * u * (1.6 - .6 * u))        # speeds up, then levels off
        return line_z - (f - tl) * (15.24 * 1.2 / (tl - t0))        # steady rate after 50 ft
    pos, follow = {}, {}
    for f in range(f0, f1 + 1):
        t = (f - f0) / FPS
        flutter = C.smooth(C.ramp(f, 470, 540))
        sway = Vector((math.sin(t * 2.6) * .045 * flutter, math.sin(t * 1.7 + .5) * .025 * flutter, 0))
        p = Vector((start.x, start.y, zf(f))) + sway
        tilt = .55 * flutter * math.sin(t * 2.6 + 1.2)
        q = Quaternion(Vector((0, 0, 1)), .5 * t) @ Quaternion(Vector((0, 1, 0)), tilt) @ Quaternion(Vector((1, 0, 0)), .25 + .3 * math.sin(t * 1.7))
        pos[f] = p
        strength = C.smooth(C.ramp(f, 398, 422)) * (1 - .3 * C.smooth(C.ramp(f, 577, 610)))
        follow[f] = (p, strength)
        key_obj(coin, f, p, q)
    air_fx(s, follow)
    speed = {}
    for f in range(f0, f1 + 1):
        speed[f] = 0 if f < 500 else min(25, round(25 * C.ease_out(C.ramp(f, 500, 577), 1.6)))
    OUT["S3_speed"] = speed
    OUT["S3_line"] = 577
    # camera on the building side looking out: macro with the air, rise above to see the flat face, ease back for the flutter
    for f in range(f0, f1 + 1):
        c = pos[f]
        k1 = C.smooth(C.ramp(f, 440, 505))
        k2 = P("dive", C.ramp(f, 505, 590))
        k3 = C.smooth(C.ramp(f, 600, 690))
        ang = math.radians(24 - 46 * k1 + 14 * k3)
        r = .15 + .03 * k2 + .01 * k3
        h = .06 + .05 * k1 + .01 * k2 + .02 * k3
        eye = c + Vector((math.sin(ang) * r, math.cos(ang) * r, h))
        F.frame_point(cam, eye, c, u=.5, v=.62, iters=12)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cam.data.dof.focus_distance = (eye - c).length
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
    cam.data.dof.aperture_fstop = 7.0
    linearize(cam, coin)
    return cam


def s4(rig):
    s = "S4"
    cam = new_cam(s, 30)
    coin = coin_copy(s)
    coin.scale = (2.2, 2.2, 2.2)
    f0, f1 = rng_f(s)
    crown = crown_at(726) + Vector((.0, -.012, -.022))
    hit = 727
    for f in range(f0, f1 + 1):
        t = (f - f0) / FPS
        u = (f - hit) / FPS
        if f <= hit:
            p = crown + Vector((.025 * math.sin(t * 2.6), .01 * math.sin(t * 1.7), .035 - u * .8))
            q = Quaternion(Vector((0, 0, 1)), .6 * t) @ Quaternion(Vector((0, 1, 0)), .35 * math.sin(t * 2.6)) @ Quaternion(Vector((1, 0, 0)), .7)
        else:
            p = crown + Vector((0, 0, .035)) + Vector((.35 * u, -.45 * u, .7 * u - 4.9 * u * u))
            p.z = max(p.z, GROUND + .001)
            q = Quaternion(Vector((1, .4, 0)).normalized(), 14 * u) if p.z > GROUND + .002 else Quaternion(Vector((0, 0, 1)), 1.0)
        key_obj(coin, f, p, q)
    for f in range(f0, f1 + 1):
        k = P("steady_push", C.ramp(f, f0, 724))
        k2 = C.smoother(C.ramp(f, 742, 776))
        eye = crown + Vector((.60, -.62, -.12)).lerp(Vector((.47, -.48, -.10)), k)
        eye = eye.lerp(crown + Vector((.34, -.46, -.16)), k2)
        headc = crown + Vector((0, -.04, -.11))
        F.frame_point(cam, eye, headc, u=.5 - .04 * (1 - k2), v=.6 - .02 * k2)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cam.data.dof.focus_distance = (eye - headc).length
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
    cam.data.dof.aperture_fstop = 2.4
    linearize(cam, coin)
    return cam


def s5():
    s = "S5"
    cam = new_cam(s, 35)
    import props
    importlib.reload(props)
    old = bpy.data.objects.get("Pen")
    if old:
        for o in [old] + list(old.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    pen = props.pen()
    for o in [pen] + list(pen.children_recursive):
        C.link(o, shot_col(s))
    props.wood_grain(bpy.data.materials["bench_wood"])
    f0, f1 = rng_f(s)
    hit = 906
    tipz = SEAT_Z - .034
    land = Vector((BENCH.x + .1, BENCH.y - .06, tipz + .074))
    top_z = 70.0
    zs = {}
    for f in range(f0, f1 + 1):
        if f <= hit:
            u = (f - f0) / (hit - f0)
            z = top_z - (top_z - land.z) * (u ** 1.7)
            wob = .05 * (1 - u) * math.sin(f * .7)
            q = Quaternion(Vector((0, 0, 1)), f * .05) @ Quaternion(Vector((1, 0, 0)), math.radians(6) + wob)
        else:
            z = land.z
            d = f - hit
            q = Quaternion(Vector((0, 0, 1)), hit * .05) @ Quaternion(Vector((1, 0, 0)), math.radians(6) + .16 * math.exp(-d / 6.0) * math.sin(d * 1.8))
        zs[f] = z
        key_obj(pen, f, Vector((land.x, land.y, z)), q)
    # splinters kicked up at the impact
    wood = bpy.data.materials["bench_wood"]
    rnd = random.Random(9)
    tip = Vector((land.x, land.y, SEAT_Z))
    for i in range(7):
        nm = f"splinter_{i}"
        o = bpy.data.objects.get(nm)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
        o = C.box(nm, (rnd.uniform(.008, .016), .0025, .0016), tip, shot_col(s), wood)
        o.rotation_mode = 'QUATERNION'
        ang = rnd.uniform(0, 2 * math.pi)
        v = Vector((math.cos(ang) * rnd.uniform(.25, .5), math.sin(ang) * rnd.uniform(.25, .5), rnd.uniform(.8, 1.3)))
        spin = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        tl = 2 * v.z / 9.8                                   # time to come back down to the seat
        rest = tip + Vector((v.x * tl, v.y * tl, .0012))
        for f in range(f0, f1 + 1):
            if f < hit:
                p, q, sc = tip, Quaternion(), (0, 0, 0)
            else:
                t = (f - hit) / FPS
                if t < tl:
                    p, q = tip + v * t + Vector((0, 0, -4.9 * t * t)), Quaternion(spin, 14 * t)
                else:
                    p, q = rest, Quaternion(Vector((0, 0, 1)), ang)
                sc = (1, 1, 1)
            key_obj(o, f, p, q, sc)
        linearize(o)
    fl = bpy.data.objects.get("PenFlash")
    if fl:
        bpy.data.objects.remove(fl, do_unlink=True)
    # camera: rides down beside the pen, swings round to the front of the bench as it lands, then a slow push on the hold
    for f in range(f0, f1 + 1):
        p = Vector((land.x, land.y, zs[f]))
        k = C.smoother(C.ramp(f, hit - 44, hit + 4))
        ang = math.radians(80 + 55 * k)
        r = .34 - .06 * k - .03 * C.smooth(C.ramp(f, hit + 4, f1))
        h = .10 + .02 * k
        base = p if f <= hit else Vector((land.x, land.y, land.z))
        eye = base + Vector((math.sin(ang) * r, math.cos(ang) * r, h))
        aim = base + Vector((0, 0, -.10)).lerp(Vector((0, .01, -.035)), k)
        key_cam(cam, f, eye, aim, focus=(eye - base).length)
    cam.data.dof.aperture_fstop = 4.0
    linearize(cam, pen)
    return cam


def build_all(coin_start, coin_rot):
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 0, END - 1
    for s in SHOTS:
        c = bpy.data.collections.get("SH_" + s)
        if c:
            for o in list(c.objects):
                if o.name.startswith(("CAM_", "Coin_", "air_", "ring_", "Line50", "SkullGlow")):
                    bpy.data.objects.remove(o, do_unlink=True)
    bench()
    rig, ph = pose_walker()
    walker_life(rig)
    coin_start, coin_rot = dropper_release()
    cams = {"S1A": s1a(coin_start, coin_rot), "S1B": s1b(rig), "S2": s2(), "S3": s3(), "S4": s4(rig), "S5": s5()}
    # falling shots are already analytic and object-locked; only the street shots get extra smoothing
    for s, sig, keep in (("S1B", 2.0, ((140, 181),)), ("S4", 2.0, ())):
        smooth_cam(cams[s], *rng_f(s), sigma=sig, keep=keep)
    # yellow outline highlights on the word that names the object (no on-screen text besides captions)
    highlight([bpy.data.objects["Coin_S1A"]], 19, 44, .14, "S1A")
    highlight([bpy.data.objects["Coin_S3"]], 452, 502, .14, "S3")
    pen_parts = [bpy.data.objects[n] for n in ("pen_barrel", "pen_cone", "pen_plug")]
    highlight(pen_parts, 803, 840, .4, "S5")
    json.dump({k: ({str(f): v for f, v in d.items()} if isinstance(d, dict) else d) for k, d in OUT.items()},
              open(os.path.join(C.ROOT, "build", "overlay_data.json"), "w"))
    sc.frame_set(0)
    print("animated:", {k: v.name for k, v in cams.items()})
    return cams
