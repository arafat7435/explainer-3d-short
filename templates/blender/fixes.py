"""Look fixes: lobby glass shows the warm interior, Walker's sweater is plain (no printed logo), bench colours."""
import os
import bpy, sys, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
importlib.reload(C)


def lobby_glass():
    m = bpy.data.materials["lobby_glass"]
    b = C.bsdf_of(m)
    b.inputs["Transmission Weight"].default_value = 0.0
    b.inputs["Base Color"].default_value = (*C.srgb("#22323a"), 1)
    b.inputs["Roughness"].default_value = .03
    b.inputs["Alpha"].default_value = .42
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    inner = C.bsdf_of(bpy.data.materials["lobby_interior"])
    inner.inputs["Base Color"].default_value = (*C.srgb("#e6d6bd"), 1)
    inner.inputs["Emission Color"].default_value = (*C.srgb("#ffe2bd"), 1)
    inner.inputs["Emission Strength"].default_value = .35


def plain_top(prefix="Walker.male_casualsuit02", tint="#35567d", split_frac=.60):
    """Above split_frac of the garment's height: flat tinted knit; below: the original jeans texture."""
    o = bpy.data.objects[prefix]
    for slot in o.material_slots:
        m = slot.material
        nt = m.node_tree
        b = C.bsdf_of(m)
        if not b.inputs["Base Color"].is_linked:
            continue
        src = b.inputs["Base Color"].links[0].from_socket
        if src.node.type == 'MIX' and src.node.label == "plain_top":
            src = src.node.inputs[6].links[0].from_socket if src.node.inputs[6].is_linked else src
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        gt = nt.nodes.new("ShaderNodeMath")
        gt.operation = 'GREATER_THAN'
        gt.inputs[1].default_value = split_frac
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        knit = nt.nodes.new("ShaderNodeMix")
        knit.data_type, knit.blend_type = 'RGBA', 'MULTIPLY'
        knit.inputs["Factor"].default_value = .25
        knit.inputs["A"].default_value = (*C.srgb(tint), 1)
        nt.links.new(src, bw.inputs[0])
        nt.links.new(bw.outputs[0], knit.inputs["B"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = 'RGBA'
        mix.label = "plain_top"
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], gt.inputs[0])
        nt.links.new(gt.outputs[0], mix.inputs["Factor"])
        nt.links.new(src, mix.inputs["A"])
        nt.links.new(knit.outputs["Result"], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])


def bench_colours():
    C.bsdf_of(bpy.data.materials["bench_wood"]).inputs["Base Color"].default_value = (*C.srgb("#b5804f"), 1)
    C.bsdf_of(bpy.data.materials["bench_wood"]).inputs["Roughness"].default_value = .5
    C.bsdf_of(bpy.data.materials["bench_steel"]).inputs["Base Color"].default_value = (*C.srgb("#26282c"), 1)


if __name__ == "__main__":
    lobby_glass()
    plain_top()
    bench_colours()
