"""Export the benchmark layer separately from the centre geometry."""

import json
from pathlib import Path

import benchmark_props
import benchmark_retail
import bpy
import export
import numpy as np
import shapely as sh
from photo_mirror import flat_normals
from street_people import _Mesh, make_person
from street_trees import make_tree
from union_castle import Geometry

OUT = Path("unreal/CityForge/Saved/Benchmark")


def crown(index):
    # Reuse the exact summer tree scaffold. Shorten each pair of triangles
    # around the petiole, varying the leaf fall in coherent twig groups.
    tri, colors = make_tree(index)["foliage"]
    rng = np.random.default_rng(1169 + index)
    keep = np.repeat(rng.random(len(tri) // 12) > 0.19, 12)
    pairs = tri[keep].reshape(-1, 2, 3, 3)
    start = pairs[:, 0, 0]
    tip = start + 0.73 * (pairs[:, 1, 2] - start)
    left, right = pairs[:, 0, 2], pairs[:, 0, 1]
    width = (left - right) * 0.285
    centre = start + 0.73 * ((left + right) * 0.5 - start)
    xyz = np.stack(
        [start, centre - width, centre + width, centre + width, centre - width, tip],
        axis=1,
    ).reshape(-1, 3, 3)
    uv = np.tile(
        np.array(
            [[[0.5, 0], [0, 0.42], [1, 0.42]], [[1, 0.42], [0, 0.42], [0.5, 1]]], "f"
        ),
        (len(start), 1, 1),
    )
    return xyz, colors[keep], uv


class CloseFigure(_Mesh):
    """Round the foreground figure and drape the hem over the stride."""

    def loft(self, rings, colour):
        rows = np.asarray(rings)
        if len(rows[0]) >= 10:
            # Interpolate the original contours with a periodic cubic.
            a, b, c, d = [np.roll(rows, k, axis=1) for k in (1, 0, -1, -2)]
            sections = []
            for t in (0.0, 1 / 3, 2 / 3):
                sections.append(
                    0.5
                    * (
                        2 * b
                        + (c - a) * t
                        + (2 * a - 5 * b + 4 * c - d) * t * t
                        + (3 * (b - c) + d - a) * t**3
                    )
                )
            rows = np.stack(sections, axis=2).reshape(len(rows), -1, 3)
        if len(rows) > 8 and np.isclose(rows[0, 0, 2], 0.447):
            u = np.linspace(0, 2 * np.pi, len(rows[0]), endpoint=False)
            for section in rows[:4]:
                z = section[0, 2]
                folds = (
                    0.011 * np.sin(11 * u + 1.8 * z) + 0.005 * np.cos(16 * u - 3.1 * z)
                ) * max(0, 1.7 - z * 1.69)
                section[:, :2] += (
                    np.stack([np.cos(u), np.sin(u)], axis=1) * folds[:, None]
                )
                section[:, 2] += 0.009 * np.sin(4 * u) * max(0, 1.74 - z * 2)
        super().loft(rows, colour)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    OUT.mkdir(parents=True, exist_ok=True)
    model = Geometry()
    benchmark_retail.build(model)
    occupied = benchmark_props.build(model)
    (OUT / "obstacles.json").write_text(
        json.dumps([sh.to_geojson(p) for p in occupied])
    )
    files = []
    with flat_normals():
        for label in [*model.parts, "Person3", *(f"Tree{i}" for i in range(4))]:
            if label == "Person3":
                role = "cloth"
                xyz, rgb = make_person(3, mesh_type=CloseFigure)
                uv = None
            elif label.startswith("Tree"):
                role = "foliage"
                xyz, rgb, uv = crown(int(label[-1]))
            else:
                role = label
                xyz, rgb = map(np.array, zip(*model.parts[role]))
                uv = None
            xyz = xyz.astype("f")
            colour = rgb.astype("f") / 255
            rgba = np.ones((len(xyz), 3, 4), "f")
            rgba[:, :, :3] = np.where(
                colour <= 0.04045, colour / 12.92, ((colour + 0.055) / 1.055) ** 2.4
            )[:, None, :]
            if not np.isfinite(xyz).all():
                raise ValueError(role)
            files.append(
                export.export_piece(
                    (OUT / f"SM_CF_Benchmark_{label}.fbx").resolve(),
                    xyz,
                    rgba,
                    role,
                    surface_uv=uv,
                )
            )
    (OUT / "manifest.json").write_text(json.dumps({"files": files}, indent=1))
    print(sum(f["triangles"] for f in files), "triangles")


if __name__ == "__main__":
    main()
