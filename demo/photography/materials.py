"""Metre-scale Cycles materials for vertex-coloured CityForge meshes."""

from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[2]


def simple(name, rgb, rough=0.7, metal=0, glow=0):
    mat = bpy.data.materials.new(name)
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    if glow:
        shader.inputs["Emission Color"].default_value = (*rgb, 1)
        shader.inputs["Emission Strength"].default_value = glow
    return mat


def project(obj, tile):
    """Dominant-axis box projection in world metres, including imported transforms."""
    mesh = obj.data
    uv = mesh.uv_layers.new(name="Metric")
    matrix = obj.matrix_world
    coords = [matrix @ v.co for v in mesh.vertices]
    rot = matrix.to_3x3().inverted().transposed()
    for f in mesh.polygons:
        n = rot @ f.normal
        axis = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][axis]
        sign = 1 if (n[axis] > 0) != (axis == 1) else -1
        for i in f.loop_indices:
            point = coords[mesh.loops[i].vertex_index]
            uv.data[i].uv = (sign * point[a] / tile, point[b] / tile)
    mesh.uv_layers.active = uv


def scanned(name, asset, wet=False, ground=False, vertex=None, stain=True):
    mat = simple(name, (0.45, 0.35, 0.25))
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")

    def connect(value, inp):
        if hasattr(value, "node"):
            tree.links.new(value, inp)
        else:
            inp.default_value = value

    def node(kind, **inputs):
        n = tree.nodes.new("ShaderNode" + kind)
        for k, v in inputs.items():
            connect(v, n.inputs[k])
        return n

    def texture(key):
        n = node("TexImage")
        n.image = bpy.data.images.load(
            str(ROOT / "runs/pbr" / f"{asset}_{key}_2k.jpg"), check_existing=True
        )
        if key != "diff":
            n.image.colorspace_settings.name = "Non-Color"
        return n.outputs[0]

    def math(op, a, b):
        n = node("Math")
        n.operation = op
        connect(a, n.inputs[0])
        connect(b, n.inputs[1])
        return n.outputs[0]

    def blend(a, b, t=1.0, mode="MULTIPLY"):
        n = node("MixRGB")
        n.blend_type = mode
        for v, socket in zip([t, a, b], n.inputs):
            connect(v, socket)
        return n.outputs[0]

    def ramp(value, start, end, low, high):
        n = node("MapRange")
        for i, v in enumerate([value, start, end, low, high]):
            connect(v, n.inputs[i])
        n.clamp = True
        return n.outputs[0]

    base = texture("diff")
    rough = texture("rough")
    normal = texture("nor_gl")
    pos = node("NewGeometry").outputs["Position"]
    noise = node(
        "TexNoise", Vector=pos, Scale=0.54, Detail=5.0, Roughness=0.67
    ).outputs[0]
    if asset == "sandstone_cracks":
        base = blend(base, (0.63, 0.99, 1.61, 1))
    if vertex:
        vc = node("VertexColor")
        vc.layer_name = vertex
        tint = blend(vc.outputs[0], (2.25, 2.38, 2.68, 1.0))
        base = blend(base, tint, 0.78)
    if ground:
        # Thin water film with pooled areas and rough, exposed ridges.
        pool = ramp(noise, 0.42, 0.565, 0.0, 1.0)
        base = blend(base, (0.57, 0.59, 0.63, 1) if wet else (1.23, 1.27, 1.35, 1))
        if wet:
            rough = ramp(pool, 0.0, 1.0, 0.37, 0.085)
            shader.inputs["Coat Weight"].default_value = 0.55
            connect(rough, shader.inputs["Coat Roughness"])
        strength = ramp(pool, 0.0, 1.0, 0.79, 0.083) if wet else 0.76
    else:
        strength = 0.67
        if stain:
            z = node("SeparateXYZ", Vector=pos).outputs["Z"]
            dirt = math("ADD", z, math("MULTIPLY", noise, 1.75))
            drip = node("VectorMath")
            drip.operation = "MULTIPLY"
            connect(pos, drip.inputs[0])
            drip.inputs[1].default_value = (3.2, 3.2, 0.39)
            streak = node(
                "TexNoise", Vector=drip.outputs[0], Scale=1.0, Detail=5.0
            ).outputs[0]
            base = blend(base, (0.27, 0.33, 0.22, 1.0), ramp(dirt, 1.0, 2.18, 1.0, 0.0))
            base = blend(
                base, (0.24, 0.23, 0.19, 1.0), ramp(streak, 0.44, 0.71, 0.0, 0.56)
            )
            base = blend(
                base, (0.38, 0.4, 0.39, 1.0), ramp(noise, 0.23, 0.57, 0.75, 0.0)
            )
        if wet:
            rough = math("MULTIPLY", rough, 0.76)
            base = blend(base, (0.64, 0.68, 0.71, 1.0))
    connect(base, shader.inputs["Base Color"])
    connect(rough, shader.inputs["Roughness"])
    mapped = node("NormalMap", Color=normal, Strength=strength)
    connect(mapped.outputs[0], shader.inputs["Normal"])
    return mat


def dress(objects, wet, night):
    layer = objects[0].data.color_attributes[0].name
    stone = scanned("Weathered sandstone", "sandstone_cracks", wet, vertex=layer)
    mortar = scanned("Recessed masonry", "medieval_blocks_06", wet, vertex=layer)
    window = simple("Leaded panes", (0.014, 0.035, 0.047), 0.14, 0.44)
    window.node_tree.nodes.get("Principled BSDF").inputs[
        "Coat Weight"
    ].default_value = 0.72
    bsdf = window.node_tree.nodes.get("Principled BSDF")
    pane = window.node_tree
    coord = pane.nodes.new("ShaderNodeNewGeometry")
    noise = pane.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4
    pane.links.new(coord.outputs["Position"], noise.inputs[0])
    bump = pane.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.29
    bump.inputs["Distance"].default_value = 0.035
    pane.links.new(noise.outputs[0], bump.inputs["Height"])
    pane.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    if night:
        bsdf.inputs["Emission Color"].default_value = (1, 0.48, 0.16, 1)
        light = pane.nodes.new("ShaderNodeMapRange")
        light.inputs[1].default_value = 0.26
        light.inputs[2].default_value = 0.78
        light.inputs[3].default_value = 0.03
        light.inputs[4].default_value = 0.24
        pane.links.new(noise.outputs[0], light.inputs[0])
        pane.links.new(light.outputs[0], bsdf.inputs["Emission Strength"])
    iron = simple("Blackened iron", (0.029, 0.027, 0.026), 0.28 if wet else 0.52, 0.78)
    brass = simple("Brass", (0.48, 0.24, 0.061), 0.39, 0.76)
    paint = simple("Enamel", (0.2, 0.16, 0.12), 0.52)
    tree = paint.node_tree
    col = tree.nodes.new("ShaderNodeVertexColor")
    col.layer_name = layer
    tree.links.new(
        col.outputs[0], tree.nodes.get("Principled BSDF").inputs["Base Color"]
    )
    for obj in objects:
        mesh = obj.data
        project(obj, 2.0)
        mesh.materials.clear()
        for m in [stone, mortar, window, iron, brass, paint]:
            mesh.materials.append(m)
        colors = mesh.color_attributes[0]
        for face in mesh.polygons:
            face.use_smooth = False
            r, g, b, _ = colors.data[
                face.loop_start if colors.domain == "CORNER" else face.vertices[0]
            ].color
            if obj.name == "Gatehouse":
                idx = 1
            elif obj.name == "Windows" and b > r * 2:
                idx = 2
            elif max(r, g, b) < 0.065:
                idx = 3
            elif r > 3 * b and r > 0.4:
                idx = 4
            elif obj.name == "Heraldry" and max(r, g, b) - min(r, g, b) > 0.12:
                idx = 5
            else:
                idx = 0
            face.material_index = idx
        bevel = obj.modifiers.new("Worn arrises", "BEVEL")
        bevel.width = 0.012 if obj.name not in {"Arches", "Windows"} else 0.004
        bevel.segments = 2
        bevel.limit_method = "ANGLE"
        bevel.angle_limit = 0.66
        bevel.use_clamp_overlap = True
        bevel.harden_normals = True
