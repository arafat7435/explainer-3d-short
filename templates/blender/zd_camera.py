"""Camera moves with the timing measured from the four reference shorts (Blender 5.x).

Each curve is the share (%) of the whole move completed at 0, 10, ... 100 % of its time.
Zoom is eased in log space, so a 12x pull-back feels even instead of rushing at one end.

    import zd_camera as zd
    zd.setup_render(frames=300)
    zd.move(cam, focus=(0, 0, 1), f0=1, f1=130, dist0=0.6, dist1=7.0, curve="reveal_pullback")
"""
import bpy
from mathutils import Vector

CURVES = {  # name: values            where it was measured
    "steady_push": [0, 12, 23, 35, 48, 60, 72, 83, 92, 98, 100],      # stitches, frames 1-130
    "dive": [0, 4, 10, 23, 42, 62, 74, 85, 94, 99, 100],              # veins, frames 1-180
    "reveal_pullback": [0, 26, 44, 58, 69, 77, 84, 89, 94, 97, 100],  # graves, frames 30-160
    "long_settle": [0, 17, 42, 59, 72, 82, 89, 93, 96, 98, 100],      # stitches, frames 716-927
    "into_transition": [0, 5, 9, 17, 25, 35, 44, 57, 71, 85, 100],    # graves, frames 206-313
    "whip": [0, 3, 8, 21, 39, 49, 72, 91, 99, 100, 100],              # graves, frames 941-958
}


def progress(curve, t):
    """Eased 0..1 position for time t in 0..1 (monotone cubic through the measured points)."""
    p = CURVES[curve]
    x = min(max(t, 0.0), 1.0) * 10
    i = min(int(x), 9)
    a = x - i

    def slope(k):
        left = p[k] - p[k - 1] if k > 0 else p[1] - p[0]
        right = p[k + 1] - p[k] if k < 10 else p[10] - p[9]
        return 0.0 if left <= 0 or right <= 0 else 2 * left * right / (left + right)

    a2, a3 = a * a, a * a * a
    v = ((2 * a3 - 3 * a2 + 1) * p[i] + (a3 - 2 * a2 + a) * slope(i)
         + (-2 * a3 + 3 * a2) * p[i + 1] + (a3 - a2) * slope(i + 1))
    return v / 100


def move(cam, focus, f0, f1, dist0, dist1, curve="dive", focus_end=None, direction=(0, -1, 0)):
    """Key `cam` every frame from dist0 to dist1 around a focus point that may also travel.

    `direction` points from the focus to the camera. Depth-of-field distance follows the move.
    """
    start = Vector(focus)
    end = Vector(focus_end) if focus_end is not None else start
    away = Vector(direction).normalized()
    cam.rotation_mode = "XYZ"
    cam.rotation_euler = (-away).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("rotation_euler", frame=f0)
    for f in range(f0, f1 + 1):
        p = progress(curve, (f - f0) / (f1 - f0))
        dist = dist0 * (dist1 / dist0) ** p
        cam.location = start.lerp(end, p) + away * dist
        cam.keyframe_insert("location", frame=f)
        cam.data.dof.focus_distance = dist
        cam.data.dof.keyframe_insert("focus_distance", frame=f)


def setup_render(frames, width=1080, height=1920, shutter=0.5):
    """Vertical frame at 29.97 fps with motion blur, matching the reference files."""
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.fps, scene.render.fps_base = 30, 1.001
    scene.frame_start, scene.frame_end = 1, frames
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = shutter
