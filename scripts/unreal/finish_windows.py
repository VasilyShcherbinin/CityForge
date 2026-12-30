"""Keep the legacy FBX geometry and UV0 bit-exact. Add opening-local UVs to glazing."""

import json
from pathlib import Path

import bpy
import export
import numpy as np
from exclude_union import array, attributes

SAVED = Path("unreal/CityForge/Saved")
OUT = SAVED / "Finish"
SOURCE = {
    "SurveyVillageBase": "SM_CF_SurveyVillageBase_CF_Marina_glass_00",
    "SurveyVillage": "SM_CF_SurveyVillage_glass",
    "Quay": "SM_CF_Quay_glass",
    "Union": "SM_CF_Union_glass",
}


def openings(xyz):
    # Consecutive ABC,ACD triangles. Ignore sloping surfaces, rail glass,
    # reveals, small highlights and applied strips representing existing blinds.
    a, b, c = xyz[:-1].transpose(1, 0, 2)
    t, u = b - a, c - b
    h = u[:, 2]
    w = np.linalg.norm(t, axis=1)
    error = np.max(np.abs(xyz[1:] - np.stack([a, c, a + u], axis=1)), axis=(1, 2))
    select = (
        (error < 0.001)
        & (abs(t[:, 2]) < 0.001)
        & (np.linalg.norm(u[:, :2], axis=1) < 0.001)
    )
    ids = np.flatnonzero(select & (w >= 0.44) & (w < 5.6) & (h > 1.105) & (h < 4.6))
    if len(ids) == 0 or np.any(np.diff(ids) == 1):
        raise ValueError("Missing or ambiguous panes")
    uv = np.zeros((*xyz.shape[:2], 2), np.float32)
    uv[ids] = [[0, 0], [1, 0], [1, 1]]
    uv[ids + 1] = [[0, 0], [1, 1], [0, 1]]
    # UE V increases downward. Offset the source V so width and height
    # are directly available in the material's UV2. Zero extent is a bypass.
    dims = np.zeros_like(uv)
    dims[:, :, 1] = 1
    dims[ids] = np.column_stack([w[ids], 1 - h[ids]])[:, None, :]
    dims[ids + 1] = dims[ids]
    # Stable variation at the centre of the physical opening. No frame noise.
    center = (a[ids] + c[ids]) * 0.5
    seed = np.rint(center * 50).astype(np.int64) @ np.array(
        [73856093, 19349663, 83492791]
    )
    rand = np.random.default_rng(1035)
    _, idx = np.unique(seed, return_inverse=True)
    keys = np.zeros_like(uv)
    keys[ids] = rand.uniform(0.002, 0.998, (len(ids), 1, 2))[idx]
    keys[ids + 1] = keys[ids]
    area = (abs(center[:, 0]) < 480) & (abs(center[:, 1]) < 460)
    return (
        {"Opening": uv, "Dimensions": dims, "Variation": keys},
        int(area.sum()),
        len(ids),
    )


def build(sources=SOURCE, out=OUT):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for label, mesh in sources.items():
        group = label.partition("_")[0]
        folder = SAVED / group
        items = json.loads((folder / "manifest.json").read_bytes())["files"]
        (item,) = [f for f in items if Path(f["file"]).stem == mesh]
        source = folder / item["file"]
        if export.digest(source) != item["sha256"]:
            raise ValueError(source)
        raw = source.read_bytes()
        xyz = array(raw, "Vertices").reshape(-1, 3, 3)
        uv, rgba = attributes(raw)
        extra, local, all_count = openings(xyz / 100)
        path = out / ("SM_F_" + label + "_glass.fbx")
        revised = export.export_piece(
            path, xyz / 100, rgba.astype("f"), "glass", surface_uv=uv, extra_uvs=extra
        )
        data = path.read_bytes()
        for key in ("Vertices", "Normals"):
            if not np.array_equal(array(raw, key), array(data, key)):
                raise ValueError((group, key))
        for a, b in zip((uv, rgba), attributes(data), strict=True):
            if not np.array_equal(a, b):
                raise ValueError("Source UV0 or colour changed")
        files.append(
            {
                **revised,
                "actor": item.get("actor", mesh),
                "replaces": mesh,
                "parent_sha256": item["sha256"],
                "panels": all_count,
                "local": local,
            }
        )
        print(mesh, local, all_count)
    (out / "manifest.json").write_text(json.dumps({"files": files}, indent=2))


if __name__ == "__main__":
    build()
