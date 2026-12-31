"""Prepare the Westquay precinct in a new staging folder using Blender Python."""

import json

import bpy
import export
import numpy as np
import precinct_bargate
import precinct_gallery
import precinct_link
import precinct_north
import precinct_south
import precinct_walk
import shapely as sh
from centre_export import OUT as CENTRE
from exclude_union import array, attributes
from finish_windows import openings
from photo_mirror import flat_normals
from portrait_export import channels
from union_castle import Geometry

OUT = CENTRE.parent / "Precinct"


def read(p):
    return json.loads(p.read_bytes())


def retire():
    files = []
    index = read(CENTRE / "index.json")
    centre = {x["role"]: x for x in read(CENTRE / "manifest.json")["files"]}
    portrait = {
        x["role"]: x
        for x in read(CENTRE.parent / "Portrait/manifest.json")
        if "replaces" in x
    }
    survey = {
        x["role"]: x
        for x in read(CENTRE / "replaced.json")
        if x["actor"].startswith("SM_CF_Survey_")
    }
    for group, role in (
        ("Centre", "plain"),
        ("Centre", "glass"),
        ("Centre", "paint"),
        ("Survey", "paint"),
        ("Survey", "glass"),
    ):
        label = f"SM_CF_{group}_{role}"
        if group == "Survey":
            item = survey[role]
            p = CENTRE / item["file"]
        elif role == "plain":
            item = centre[role]
            p = CENTRE / item["file"]
        else:
            item = portrait[role]
            p = CENTRE.parent / "Portrait" / item["file"]
        if export.digest(p) != item["sha256"]:
            raise ValueError(p)
        raw = p.read_bytes()
        xyz = array(raw, "Vertices").reshape(-1, 3, 3)
        if group == "Survey":
            mask = precinct_link.mask(role, xyz / 100)
        else:
            mask = np.zeros(len(xyz), bool)
            source = CENTRE / centre[role]["file"]
            if export.digest(source) != centre[role]["sha256"]:
                raise ValueError(source)
            original = array(source.read_bytes(), "Vertices").reshape(-1, 3, 3)
            for key in [precinct_south.ID, precinct_north.NORTH]:
                i, j = index[key]["faces"][role]
                if not np.array_equal(xyz[i:j], original[i:j]):
                    raise ValueError((key, role))
                if role == "plain" and key == precinct_south.ID:
                    mask[i:j] = np.ptp(xyz[i:j, :, 2], axis=1) > 0.001
                    if mask[i:j].sum() != 284:
                        raise ValueError("C049 roof")
                else:
                    mask[i:j] = True
        path = OUT / f"SM_W_{group}_{role}.fbx"
        files.append(retain_faces(path, label, p, item, raw, xyz, mask))
    return files


def retain_faces(path, label, p, item, raw, xyz, mask):
    role = item["role"]
    n = int(mask.sum())
    uv, rgba = attributes(raw)
    extra = {}
    if role == "glass":
        extra = channels(raw)
        extra.pop("Surface")
    keep = ~mask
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
    return dict(
        record,
        replaces=label,
        previous=p.stem,
        original=str(p),
        removed=n,
        source=item["sha256"],
    )


def new_meshes(m, folder, prefix, *, uv_builder=None):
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
        print(role, len(xyz), flush=True)
        yield export.export_piece(
            folder / f"{prefix}_{role}.fbx",
            xyz,
            rgba,
            role,
            extra_uvs=extra,
            surface_uv=uv_builder(xyz, role) if uv_builder else None,
        )


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    OUT.mkdir(parents=True, exist_ok=True)
    m = Geometry()
    obstacles = []
    with flat_normals():
        files = retire()
        for module in [
            precinct_north,
            precinct_south,
            precinct_link,
            precinct_walk,
            precinct_bargate,
            precinct_gallery,
        ]:
            before = {r: len(v) for r, v in m.parts.items()}
            module.build(m)
            if m.angles != [0]:
                raise ValueError(module)
            if module in (
                precinct_north,
                precinct_south,
                precinct_link,
                precinct_bargate,
                precinct_gallery,
            ):
                tri = np.asarray(
                    [
                        v
                        for role, parts in m.parts.items()
                        for v, _ in parts[before.get(role, 0) :]
                    ],
                    dtype="f",
                )
                np.save(OUT / (module.__name__ + ".npy"), tri)
            if hasattr(module, "obstacles"):
                obstacles.extend(sh.to_geojson(poly) for poly in module.obstacles())
            print(
                module.__name__,
                {r: len(v) - before.get(r, 0) for r, v in m.parts.items()},
            )
        (OUT / "obstacles.json").write_text(json.dumps(obstacles))
        files.extend(new_meshes(m, OUT, "SM_W"))
    (OUT / "manifest.json").write_text(json.dumps(files, indent=2))
    print([(f["role"], f["triangles"]) for f in files])


if __name__ == "__main__":
    main()
