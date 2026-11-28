"""Switch the scene to one shot: its camera, its collection visible, the others hidden."""
import bpy

SHOW_ALWAYS = {"Set", "People", "Props"}
ONLY = {"CH_Dropper": {"S1A"}}


def use(shot):
    sc = bpy.context.scene
    for c in bpy.data.collections:
        if c.name.startswith("SH_"):
            vis = c.name == "SH_" + shot
            c.hide_render = not vis
            c.hide_viewport = not vis
        elif c.name in ONLY:
            vis = shot in ONLY[c.name]
            c.hide_render = not vis
            c.hide_viewport = not vis
    sc.camera = bpy.data.objects["CAM_" + shot]
    return sc.camera
