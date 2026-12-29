"""Cycles surface treatments for the vertex-coloured district model."""

import json
from pathlib import Path

import bpy
import numpy as np

RULES = json.loads(Path(__file__).with_suffix(".json").read_text())


def surface_roles(obj):
    """Select material slots without changing triangle order or vertex colour."""
    name = obj.name.removeprefix("District_")
    mesh = obj.data
    for mix in RULES["mixed"]:
        if name not in mix["names"]:
            continue
        attr = mesh.color_attributes[0]
        # Assembly.put gives each triangle a constant colour. GLB stores linear
        # bytes and Blender imports through sRGB bytes with a little rounding.
        rgba = np.empty((len(attr.data), 4), np.float32)
        attr.data.foreach_get("color", rgba.ravel())
        indices = np.empty(len(mesh.polygons), np.int32)
        mesh.polygons.foreach_get("loop_start", indices)
        if attr.domain == "POINT":
            vertices = np.empty(len(mesh.loops), np.int32)
            mesh.loops.foreach_get("vertex_index", vertices)
            indices = vertices[indices]
        rgb = np.rint(rgba[indices, :3] * 255)
        slots = np.zeros(len(indices), np.int32)
        names = ["plain"]
        for role, palette in mix.items():
            if role == "names":
                continue
            for color in palette:
                target = np.rint(255 * (np.asarray(color) / 255) ** 2.2)
                slots[np.max(abs(target - rgb), axis=1) <= 2] = len(names)
            names.append(role)
        return names, slots
    for role, names in RULES["solid"].items():
        if any(name.endswith(n[1:]) if n.startswith("*") else name == n for n in names):
            return [role], None
    return ["plain"], None


def weather(tree, shader, tint, role):
    """World metres keep the texture independent of triangle size and UV seams."""
    link = tree.links.new
    new = tree.nodes.new
    geo = new("ShaderNodeNewGeometry")
    position = geo.outputs["Position"]

    def bind(value, socket):
        if isinstance(value, bpy.types.NodeSocket):
            link(value, socket)
        else:
            socket.default_value = value

    def math(op, a, b):
        n = new("ShaderNodeMath")
        n.operation = op
        bind(a, n.inputs[0])
        bind(b, n.inputs[1])
        return n.outputs[0]

    def vec(op, a, b):
        n = new("ShaderNodeVectorMath")
        n.operation = op
        bind(a, n.inputs[0])
        bind(b, n.inputs[1])
        return n.outputs["Value" if op == "DOT_PRODUCT" else "Vector"]

    def tint_mix(mode, amount, a, b):
        n = new("ShaderNodeMixRGB")
        n.blend_type = mode
        for i, value in enumerate([amount, a, b]):
            bind(value, n.inputs[i])
        return n.outputs[0]

    def noise(coords, scale):
        n = new("ShaderNodeTexNoise")
        link(coords, n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 3
        return n.outputs["Fac"]

    def remap(value, low, high):
        return math("ADD", low, math("MULTIPLY", value, high - low))

    bump = new("ShaderNodeBump")
    link(bump.outputs["Normal"], shader["Normal"])
    if role == "glass":
        # Opaque tinted panes represent buildings without modelled interiors.
        waviness = noise(position, 0.58)
        link(remap(waviness, 0.057, 0.165), shader["Roughness"])
        link(waviness, bump.inputs["Height"])
        bump.inputs["Distance"].default_value = 0.008
        bump.inputs["Strength"].default_value = 0.45
        # The dark backing simulates the interior behind a clear reflective coat.
        shader["Metallic"].default_value = 0.24
        shader["Coat IOR"].default_value = 1.52
        link(remap(waviness, 0.025, 0.11), shader["Coat Roughness"])
        shader["Coat Weight"].default_value = 0.83
        if "Coat Normal" in shader:
            link(bump.outputs["Normal"], shader["Coat Normal"])
        return

    # Subtle runoff in vertical bands, then smaller mineral grain.
    runoff = noise(vec("MULTIPLY", position, (1.5, 1.5, 0.32)), 1.4)
    grain = noise(position, 78 if role in {"stone", "asphalt"} else 32)
    contrast = {"stone": 0.31, "paint": 0.13, "clay": 0.31, "asphalt": 0.22}.get(
        role, 0.25
    )
    value = math(
        "ADD",
        remap(runoff, 1 - contrast, 1 + contrast),
        remap(grain, -contrast * 0.8, contrast * 0.8),
    )
    if role == "mortar":
        # Canute has individually modelled bricks over its red substrate.
        tint = tint_mix("MIX", 0.11, tint, (0.49, 0.37, 0.29, 1))
    color = tint_mix("MULTIPLY", 1, tint, value)
    height = math("MULTIPLY", grain, 0.32 if role != "paint" else 0.06)
    link(remap(grain, 0.48, 0.96), shader["Roughness"])
    if role in RULES["modules"]:
        module = RULES["modules"][role]
        # Project horizontally along the face and vertically across courses.
        # The tangent is derived analytically so separate triangles line up.
        tangent = vec("CROSS_PRODUCT", geo.outputs["True Normal"], (0, 0, 1))
        normalized = new("ShaderNodeVectorMath")
        normalized.operation = "NORMALIZE"
        link(tangent, normalized.inputs[0])
        x = normalized.outputs[0]
        y = vec("CROSS_PRODUCT", x, geo.outputs["True Normal"])
        coords = new("ShaderNodeCombineXYZ")
        link(vec("DOT_PRODUCT", position, x), coords.inputs[0])
        offset = 7.5145 if role == "buff" else 2.6
        link(
            math("SUBTRACT", vec("DOT_PRODUCT", position, y), offset), coords.inputs[1]
        )
        brick = new("ShaderNodeTexBrick")
        brick.offset = 0.5
        brick.offset_frequency = 2
        brick.squash = 1
        link(coords.outputs[0], brick.inputs["Vector"])
        brick.inputs["Scale"].default_value = 1
        brick.inputs["Brick Width"].default_value = module["width"]
        brick.inputs["Row Height"].default_value = module["height"]
        brick.inputs["Mortar Size"].default_value = module["joint"] / 2
        brick.inputs["Mortar Smooth"].default_value = 0.58
        brick.inputs["Color1"].default_value = (0.83, 0.81, 0.78, 1)
        brick.inputs["Color2"].default_value = (1.15, 1.17, 1.20, 1)
        brick.inputs["Mortar"].default_value = (0.43, 0.42, 0.41, 1)
        unit = tint_mix("MULTIPLY", 1, color, brick.outputs["Color"])
        if role == "ashlar":
            unit = tint_mix(
                "MIX", math("MULTIPLY", brick.outputs["Fac"], 0.6), unit, color
            )
        elif role != "tile":
            unit = tint_mix(
                "MIX",
                math("MULTIPLY", brick.outputs["Fac"], 0.73),
                unit,
                (0.40, 0.35, 0.29, 1),
            )
        # Do not draw high-frequency mortar into distant district views.
        detail = new("ShaderNodeMapRange")
        link(
            new("ShaderNodeCameraData").outputs["View Distance"], detail.inputs["Value"]
        )
        detail.inputs["From Min"].default_value = 18
        detail.inputs["From Max"].default_value = 60
        detail.inputs["To Min"].default_value = 1
        detail.inputs["To Max"].default_value = 0
        # Geometric caps have no horizontal wall tangent.
        vertical = vec("DOT_PRODUCT", geo.outputs["True Normal"], (0, 0, 1))
        side = math("LESS_THAN", math("ABSOLUTE", vertical, 0), 0.96)
        weight = math("MULTIPLY", side, detail.outputs[0])
        color = tint_mix("MIX", weight, color, unit)
        height = math(
            "SUBTRACT",
            height,
            math("MULTIPLY", weight, brick.outputs["Fac"]),
        )
    link(color, shader["Base Color"])
    link(height, bump.inputs["Height"])
    bump.inputs["Distance"].default_value = 0.004
    bump.inputs["Strength"].default_value = 0.58
