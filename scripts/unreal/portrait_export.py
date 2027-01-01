"""Prepare the second street pass in a new staging folder using Blender Python."""

import json
from pathlib import Path

import bpy
import export
import numpy as np
import portrait_shops
from centre_export import OUT as CENTRE
from exclude_union import array, attributes
from finish_windows import openings
from photo_mirror import flat_normals
from union_castle import Geometry

OUT = CENTRE.parent / "Portrait"


def channels(raw):
    # Blender's unindexed FBX arrays are ordered by UV layer.
    result = {}
    for name in ["Surface", "Opening", "Dimensions", "Variation"]:
        raw = raw[raw.index(b"\x02UVd") :]
        st = array(raw, "UV").reshape(-1, 2)[array(raw, "UVIndex", indices=True)]
        result[name] = st.reshape(-1, 3, 2).astype("f")
        raw = raw[raw.index(b"\x07UVIndexi") + 9 :]
    return result


def clear_shops(row):
    files = []
    a, b = np.array(row["outline"][0])[[13, 0]]
    t = (b - a) / np.linalg.norm(b - a)
    for item in json.loads((CENTRE / "manifest.json").read_bytes())["files"]:
        role = item["role"]
        if role not in {"brick", "glass", "paint"}:
            continue
        p = CENTRE / item["file"]
        if export.digest(p) != item["sha256"]:
            raise ValueError(p)
        raw = p.read_bytes()
        xyz = array(raw, "Vertices").reshape(-1, 3, 3)
        local = xyz * 0.01
        local[:, :, :2] = (local[:, :, :2] - (a + b) / 2) @ np.array(
            [t, t[::-1] * [1, -1]]
        ).T
        local[:, :, 2] -= row["ground"]
        lo, hi = local.min(axis=1), local.max(axis=1)
        # Restrict to full backing walls and doors crossing the display area.
        mask = (lo < [8.7, 0.484, 3.30]).all(1) & (hi > [-5.15, -0.095, 0.10]).all(1)
        if role == "paint":
            mask &= (
                (hi[:, 0] - lo[:, 0] > 0.8)
                & (hi[:, 2] - lo[:, 2] > 1)
                & (hi[:, 1] < 0.484)
            )
        n = int(mask.sum())
        if n != {"paint": 24, "brick": 10, "glass": 12}[role]:
            raise ValueError((role, n))
        uv, rgba = attributes(raw)
        extra = {}
        if role == "glass":
            extra = channels(raw)
            extra.pop("Surface")
        keep = ~mask
        path = OUT / ("SM_P_Retained_" + role + ".fbx")
        record = export.export_piece(
            path,
            xyz[keep] / 100,
            rgba[keep].astype("f"),
            role,
            surface_uv=uv[keep].astype("f"),
            extra_uvs={k: v[keep] for k, v in extra.items()},
        )
        new = path.read_bytes()
        if not np.array_equal(array(new, "Vertices").reshape(-1, 3, 3), xyz[keep]):
            raise ValueError(path)
        for old, retained in zip((uv, rgba), attributes(new), strict=True):
            if not np.allclose(old[keep], retained, atol=1e-6):
                raise ValueError("Corner attributes")
        if extra:
            result = channels(new)
            for name, coords in extra.items():
                if not np.allclose(result[name], coords[keep], atol=1e-6):
                    raise ValueError(name)
        files.append(dict(record, replaces=p.stem, removed=n, source=item["sha256"]))
    return files


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    OUT.mkdir(parents=True, exist_ok=True)
    rows = {
        r["id"]: r
        for r in json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())[
            "extension"
        ]
    }
    m = Geometry()
    with flat_normals():
        files = clear_shops(rows["way/251422067"])
        portrait_shops.rooms(m, rows["way/251422067"])
        portrait_shops.parfait(m, rows["way/168802132"])
        portrait_shops.slug(m, rows["way/251422065"])
        add_landmarks(m)
        for role, parts in m.parts.items():
            if not parts:
                continue
            xyz, rgb = map(np.array, zip(*parts))
            xyz = xyz.astype("f")
            if not np.isfinite(xyz).all() or rgb.min() < 0 or rgb.max() > 255:
                raise ValueError(role)
            c = rgb.astype("f") / 255
            rgba = np.ones((len(xyz), 3, 4), "f")
            rgba[:, :, :3] = np.where(
                c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4
            )[:, None, :]
            extra = openings(xyz)[0] if role == "glass" else None
            files.append(
                export.export_piece(
                    OUT / f"SM_P_{role}.fbx", xyz, rgba, role, extra_uvs=extra
                )
            )
    (OUT / "manifest.json").write_text(json.dumps(files, indent=2))
    print([(f["role"], f["triangles"]) for f in files])


def add_landmarks(m):
    import portrait_guildhall
    import portrait_park
    import portrait_prudential

    for module in (portrait_prudential, portrait_park, portrait_guildhall):
        module.build(m)
        if m.angles != [0]:
            raise ValueError(module.__name__)


if __name__ == "__main__":
    main()
