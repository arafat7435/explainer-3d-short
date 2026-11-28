"""Rig helpers for the MPFB game_engine skeleton: IK arm targets, hand orientation, finger curls, bone offsets."""
import bpy, math
from mathutils import Vector, Quaternion, Matrix, Euler

X = Vector((1, 0, 0))


def empty(name, loc, size=.05, parent=None, coll="Rig"):
    import common as C
    e = bpy.data.objects.get(name)
    if e is None:
        e = bpy.data.objects.new(name, None)
        C.col(coll).objects.link(e)
    e.empty_display_size = size
    e.parent = parent
    e.location = loc
    e.rotation_mode = 'QUATERNION'
    return e


def ik_arm(rig, side, target, pole, pole_angle=-90.0):
    pb = rig.pose.bones[f"lowerarm_{side}"]
    for c in list(pb.constraints):
        pb.constraints.remove(c)
    c = pb.constraints.new("IK")
    c.target, c.pole_target, c.chain_count = target, pole, 2
    c.pole_angle = math.radians(pole_angle)
    c.use_tail = True
    return c


def hand_follow(rig, side, rot_empty):
    pb = rig.pose.bones[f"hand_{side}"]
    for c in list(pb.constraints):
        pb.constraints.remove(c)
    c = pb.constraints.new("COPY_ROTATION")
    c.target = rot_empty
    c.target_space = c.owner_space = 'WORLD'
    return c


def hand_world_quat(rig, side, fingers_dir, palm_normal):
    """World rotation for hand_<side> so its Y (wrist->knuckles) points along fingers_dir and its palm (+Z local) along palm_normal."""
    y = Vector(fingers_dir).normalized()
    z = Vector(palm_normal)
    z = (z - y * z.dot(y)).normalized()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed().to_quaternion()


def bone_offset(rig, name, f, x=0.0, y=0.0, z=0.0):
    """Key an extra rotation (radians about armature X/Y/Z, in the parent's frame) on bone `name` at frame f."""
    pb = rig.pose.bones[name]
    pb.rotation_mode = 'QUATERNION'
    R = rig.data.bones[name].matrix_local.to_quaternion()
    pb.rotation_quaternion = R.inverted() @ Euler((x, y, z)).to_quaternion() @ R
    pb.keyframe_insert("rotation_quaternion", frame=f)


FINGERS = ("index", "middle", "ring", "pinky")


def curl(rig, side, f, amounts, thumb=None):
    """amounts: dict finger -> (a1, a2, a3) curl radians per joint; thumb: (a1, a2, a3, spread)."""
    for fn, a in amounts.items():
        for i, ang in enumerate(a, 1):
            pb = rig.pose.bones[f"{fn}_0{i}_{side}"]
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = Quaternion(X, ang)
            pb.keyframe_insert("rotation_quaternion", frame=f)
    if thumb:
        for i, ang in enumerate(thumb[:3], 1):
            pb = rig.pose.bones[f"thumb_0{i}_{side}"]
            pb.rotation_mode = 'QUATERNION'
            q = Quaternion(X, ang)
            if i == 1 and len(thumb) > 3:
                q = Quaternion(Vector((0, 0, 1)), thumb[3]) @ q
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=f)
