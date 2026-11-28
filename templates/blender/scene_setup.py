"""Render settings, sky (with a 'vacuum' slider that turns it into black space with stars) and the sun."""
import os
import sys
import importlib
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
importlib.reload(C)


def world():
    w = bpy.data.worlds.get("Sky") or bpy.data.worlds.new("Sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    t = C.NT(w)
    tc = t.n("ShaderNodeTexCoord")
    sp = t.n("ShaderNodeSeparateXYZ")
    t.ln(tc.outputs["Generated"], sp.inputs[0])
    z = sp.outputs[2]
    # Generated coords of the world run 0..1 on each axis from the view direction; z is -1..1 mapped by the normal
    tcn = t.n("ShaderNodeNewGeometry")
    spn = t.n("ShaderNodeSeparateXYZ")
    t.ln(tcn.outputs["Incoming"], spn.inputs[0])
    z = t.math("MULTIPLY", spn.outputs[2], -1.0)
    up = t.math("POWER", t.math("MAXIMUM", z, 0.0), .45)
    sky = t.mixc(up, C.srgb("#b4ecf7"), C.srgb("#1594c8"))
    below = t.math("GREATER_THAN", z, -.02)
    sky = t.mixc(below, C.srgb("#a9dcea"), sky)
    # stars for the vacuum look
    vor = t.n("ShaderNodeTexVoronoi", in_Scale=420.0)
    t.ln(tc.outputs["Generated"], vor.inputs["Vector"])
    star = t.math("LESS_THAN", vor.outputs["Distance"], .045)
    twinkle = t.math("MULTIPLY", star, t.math("POWER", vor.outputs["Color"] if False else vor.outputs["Distance"], 0.0))
    space = t.mixc(t.math("MULTIPLY", twinkle, 1.0), C.srgb("#020306"), (1.0, 1.0, 1.0))
    vac = t.n("ShaderNodeValue")
    vac.name = vac.label = "vacuum"
    vac.outputs[0].default_value = 0.0
    camray = t.n("ShaderNodeLightPath")
    cam_vac = t.math("MULTIPLY", vac.outputs[0], camray.outputs["Is Camera Ray"])
    colr = t.mixc(cam_vac, sky, space)
    strength = t.math("SUBTRACT", 1.0, t.math("MULTIPLY", vac.outputs[0], .75))
    # what the camera sees is the saturated sky; what lights the scene is a paler, less blue version of it
    light_col = t.mixc(.62, sky, C.srgb("#e8eef2"))
    colr = t.mixc(camray.outputs["Is Camera Ray"], light_col, colr)
    bg = t.n("ShaderNodeBackground")
    t.ln(colr, bg.inputs["Color"])
    t.ln(strength, bg.inputs["Strength"])
    out = t.n("ShaderNodeOutputWorld")
    t.ln(bg.outputs[0], out.inputs[0])
    w.mist_settings.start, w.mist_settings.depth, w.mist_settings.falloff = 60.0, 1600.0, 'QUADRATIC'
    return w


def sun():
    s = bpy.data.objects.get("Sun")
    if s is None:
        ld = bpy.data.lights.new("Sun", "SUN")
        s = bpy.data.objects.new("Sun", ld)
        C.col("Lights").objects.link(s)
    s.data.energy = 4.2
    s.data.angle = 0.03
    s.data.color = C.srgb("#fff2df")
    from mathutils import Vector
    d = Vector((.42, .62, -.66)).normalized()    # light travels toward +x,+y,down: lights the -Y facade from front-left
    s.rotation_mode = 'QUATERNION'
    s.rotation_quaternion = d.to_track_quat('-Z', 'Y')
    return s


def render():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
    sc.render.fps, sc.render.fps_base = C.FPS, 1.0
    sc.frame_start, sc.frame_end = 0, C.END - 1
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = .5
    e = sc.eevee
    for k, v in (("use_raytracing", True), ("taa_render_samples", 32), ("use_shadows", True),
                 ("shadow_ray_count", 2), ("shadow_step_count", 8), ("use_fast_gi", True)):
        if hasattr(e, k):
            setattr(e, k, v)
    vs = sc.view_settings
    vs.view_transform = 'AgX'
    looks = [i.identifier for i in vs.bl_rna.properties["look"].enum_items]
    for want in ("AgX - Medium High Contrast", "AgX - Punchy", "Medium High Contrast"):
        if want in looks:
            vs.look = want
            break
    vs.exposure = 0.0
    sc.view_layers[0].use_pass_mist = True
    print("looks:", looks, "->", vs.look)


if __name__ == "__main__":
    for o in list(bpy.data.objects):
        if o.name in ("Cube", "Light"):
            bpy.data.objects.remove(o, do_unlink=True)
    world()
    sun()
    render()
