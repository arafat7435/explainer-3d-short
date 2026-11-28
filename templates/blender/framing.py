"""Aim a camera so a world point lands at a chosen spot in the frame (u, v in 0..1, v up), with a level horizon.

Solved directly from the lens (no scene updates): Newton iteration on yaw/pitch with a numerical Jacobian."""
import math
import bpy
from mathutils import Vector, Quaternion


def quat(yaw, pitch, roll=0.0):
    """Camera looking along (sin yaw cos pitch, cos yaw cos pitch, sin pitch), up = +Z, then rolled."""
    d = Vector((math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
    q = d.to_track_quat('-Z', 'Y')
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    return q


def half_extents(cam):
    """tan of half the horizontal and vertical field of view for the scene's render size."""
    sc = bpy.context.scene
    w = sc.render.resolution_x * sc.render.pixel_aspect_x
    h = sc.render.resolution_y * sc.render.pixel_aspect_y
    cd = cam.data
    fit = cd.sensor_fit
    if fit == 'AUTO':
        fit = 'HORIZONTAL' if w >= h else 'VERTICAL'
    sensor = cd.sensor_width if (cd.sensor_fit == 'AUTO' or fit == 'HORIZONTAL') else cd.sensor_height
    t = sensor / 2 / cd.lens
    if fit == 'HORIZONTAL':
        return t, t * h / w
    return t * w / h, t


def screen_uv(q, eye, point, tx, ty):
    loc = q.inverted() @ (Vector(point) - Vector(eye))
    z = -loc.z
    if z <= 1e-6:
        return None
    return loc.x / z / (2 * tx) + .5, loc.y / z / (2 * ty) + .5


def solve(cam, eye, point, u=.5, v=.5, roll=0.0):
    tx, ty = half_extents(cam)
    d = (Vector(point) - Vector(eye)).normalized()
    yaw, pitch = math.atan2(d.x, d.y), math.asin(max(-1, min(1, d.z)))
    for _ in range(30):
        s = screen_uv(quat(yaw, pitch, roll), eye, point, tx, ty)
        if s is None:
            break
        e = (s[0] - u, s[1] - v)
        if abs(e[0]) < 1e-5 and abs(e[1]) < 1e-5:
            break
        h = 1e-4
        sy = screen_uv(quat(yaw + h, pitch, roll), eye, point, tx, ty)
        sp = screen_uv(quat(yaw, pitch + h, roll), eye, point, tx, ty)
        if sy is None or sp is None:
            break
        J = ((sy[0] - s[0]) / h, (sp[0] - s[0]) / h, (sy[1] - s[1]) / h, (sp[1] - s[1]) / h)
        det = J[0] * J[3] - J[1] * J[2]
        if abs(det) < 1e-9:
            break
        dy = (J[3] * e[0] - J[1] * e[1]) / det
        dp = (-J[2] * e[0] + J[0] * e[1]) / det
        step = max(abs(dy), abs(dp))
        if step > .3:
            dy, dp = dy * .3 / step, dp * .3 / step
        yaw -= dy
        pitch = max(-1.5607, min(1.5607, pitch - dp))
    return quat(yaw, pitch, roll)


def frame_point(cam, eye, point, u=.5, v=.5, roll=0.0, iters=None):
    cam.location = eye
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = solve(cam, eye, point, u, v, roll)
    return cam.rotation_quaternion.copy()
