"""Export original street details with the district's centimetre / linear FBX convention."""

import json
from pathlib import Path

import bpy
import numpy as np
from export import LIMIT, export_piece
from street_cars import make_car
from street_people import make_person
from street_trees import make_tree

OUT = Path("unreal/CityForge/Saved/StreetInputs").resolve()
PALETTE = {
    "yellow": (204, 163, 61),
    "line": (214, 211, 192),
    "curb": (148, 142, 131),
    "drain": (51, 53, 53),
}


def street_light():
    """Tapered galvanised column with service collar, outreach arm and LED head."""
    mesh, colors = [], []

    def ring(start, end, r, s, col):
        p, q = np.array(start), np.array(end)
        v = q - p
        v = v / np.linalg.norm(v)
        a = np.linspace(0, 2 * np.pi, 17)[:, None]
        radius = np.cos(a) * np.cross(v, [0, 1, 0]) + np.sin(a) * [0, 1, 0]
        u, w = p + r * radius, q + s * radius
        for i in range(16):
            mesh.extend([[u[i], u[i + 1], w[i]], [w[i], u[i + 1], w[i + 1]]])
            colors.extend([col, col])

    pole = (106, 112, 111)
    dark = (58, 63, 64)
    ring((0, 0, 0), (0, 0, 1.35), 0.117, 0.107, dark)
    ring((0, 0, 1.35), (0, 0, 1.41), 0.107, 0.081, pole)
    ring((0, 0, 1.41), (0, 0, 7.38), 0.081, 0.047, pole)
    ring((0, 0, 7.2), (0.23, 0, 7.49), 0.046, 0.038, pole)
    ring((0.21, 0, 7.48), (1.14, 0, 7.64), 0.038, 0.036, pole)
    for z, w, h, c in [
        (7.55, 0.12, 0.19, (213, 221, 217)),
        (7.58, 0.19, 0.32, dark),
        (7.69, 0.14, 0.26, pole),
    ]:
        ring((1.38, 0, z), (1.38, 0, z + 0.045), w, h, c)
    ring((1.38, 0, 7.735), (1.38, 0, 7.79), 0.26, 0.005, dark)
    ring((1.38, 0, 7.55), (1.38, 0, 7.53), 0.12, 0.005, (211, 213, 203))
    return np.array(mesh), np.array(colors)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    items = []

    def write(label, parts):
        for role, (tri, colors) in parts.items():
            tri = tri.astype("f")
            assert np.isfinite(tri).all() and len(colors) == len(tri)
            for i in range(0, len(tri), LIMIT):
                name = f"SM_CF_{label}_{role}_{i // LIMIT}"
                xyz = tri[i : i + LIMIT]
                srgb = colors[i : i + LIMIT].astype("f") / 255
                rgb = np.where(
                    srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4
                )
                rgba = np.ones((len(xyz), 3, 4), dtype="f")
                rgba[:, :, :3] = rgb[:, None, :]
                item = export_piece(OUT / (name + ".fbx"), xyz, rgba, role)
                items.append(dict(item, group=label))

    for i in range(4):
        write(f"Tree{i}", make_tree(i))
    for i in range(6):
        write(f"Car{i}", make_car(i))
    for i in range(10):
        write(f"Person{i}", {"cloth": make_person(i)})
    write("Lamp", {"column": street_light()})
    rng = np.random.default_rng(442960)
    with np.load(OUT / "markings.npz") as marks:
        for role, tri in marks.items():
            colors = np.clip(
                np.asarray(PALETTE[role]) + rng.normal(0, 4, (len(tri), 1)), 0, 255
            )
            write("Road", {role: (tri, colors)})
    (OUT / "street.json").write_text(json.dumps(items, indent=2))
    print("Exported", len(items), "meshes")


if __name__ == "__main__":
    main()
