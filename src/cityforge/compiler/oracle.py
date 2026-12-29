"""Independent reference oracle. All coordinates here are fixture-specific."""

from itertools import combinations, pairwise

import manifold3d as md
import numpy as np
import trimesh
from shapely import LineString, Polygon, box
from shapely.ops import polygonize, unary_union

from cityforge.contracts.base import require
from cityforge.contracts.reports import CheckResult, Metric


def check(key, value, target, tol=0, severity="error"):
    return CheckResult(
        id=key,
        severity=severity,
        passed=bool(abs(value - target) <= tol),
        measured=value,
        expected=target,
        message=f"absolute tolerance {tol}",
        node_ids=(),
    )


def section(mesh, z):
    segments = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, z])
    lines = [LineString(np.round(l[:, :2], 9)) for l in segments]
    return unary_union(list(polygonize(lines)))


def same(a, b, name):
    require(
        not a.is_empty
        and a.symmetric_difference(b).area < 1e-6
        and a.boundary.hausdorff_distance(b.boundary) <= 0.001,
        name,
    )


def native(mesh):
    body = md.Manifold(
        md.Mesh64(
            np.ascontiguousarray(mesh.vertices, dtype=np.float64),
            np.ascontiguousarray(mesh.faces, dtype=np.uint64),
        )
    )
    require(body.status() == md.Error.NoError and not body.is_empty(), "bad solid")
    return body


def overlap(a, b):
    body = a ^ b
    require(body.status() == md.Error.NoError, "intersection failed")
    return body.volume()


def inspect(bundle, spec, facts):
    bundle.model.bind(spec, facts)
    model = bundle.model
    nodes = {n.id: n for n in model.nodes}
    arrays = dict(bundle.arrays)
    outer = [(0, 0), (12, 0), (12, 8), (0, 8)]
    inner = [(0.25, 0.25), (11.75, 0.25), (11.75, 7.75), (0.25, 7.75)]
    profiles = [
        Polygon((outer[i], outer[(i + 1) % 4], inner[(i + 1) % 4], inner[i]))
        for i in range(4)
    ]
    bodies = {}
    total = 0.0
    bounds = []
    for desc in model.meshes:
        a = arrays[desc.id]
        mesh = trimesh.Trimesh(a.vertices, a.faces, process=False)
        require(
            mesh.is_volume
            and mesh.body_count == 1
            and mesh.is_watertight
            and mesh.is_winding_consistent
            and mesh.area_faces.min() > 1e-12,
            desc.id + " topology",
        )
        b = native(mesh)
        owner = nodes[nodes[desc.node_id].parent_id]
        require(owner.id not in bodies, "one solid per component")
        bodies[owner.id] = b
        bounds.append(mesh.bounds)
        total += float(mesh.volume)
        if owner.kind == "roof":
            expected = box(0, 0, 12, 8)
            require(
                np.allclose(mesh.bounds, [[0, 0, 8.8], [12, 8, 9]], atol=0.001, rtol=0),
                "roof bounds",
            )
            top = np.all(
                np.isclose(mesh.triangles[:, :, 2], 9, rtol=0, atol=1e-8), axis=1
            )
            require(np.all(mesh.face_normals[top, 2] > 0.99999), "roof normals")
            cover = unary_union([Polygon(t[:, :2]) for t in mesh.triangles[top]])
            iou = cover.intersection(expected).area / cover.union(expected).area
            require(iou >= 0.9999 and abs(mesh.volume - 19.2) <= 0.001, "roof coverage")
            same(section(mesh, 8.9), expected, "roof section")
            continue
        facade = nodes[owner.parent_id]
        band = next(s for s in spec.storeys if s.id == facade.parent_id)
        side = int(facade.edge_id.split("_")[-1])
        lo, hi = band.base_z, min(8.8, band.top_z)
        profile = profiles[side]
        require(
            np.allclose(mesh.bounds[:, 2], [lo, hi], atol=0.001, rtol=0), "wall bands"
        )
        # All wall material must lie inside its convex mitred prism.
        require(
            profile.buffer(1e-8).covers(Polygon(mesh.vertices[:, :2]).convex_hull),
            "wall envelope",
        )
        holes = [
            o
            for o in facts.openings
            if o.storey_id == band.id and o.edge_id == facade.edge_id
        ]
        levels = {lo, hi}
        volume = profile.area * (hi - lo)
        for o in holes:
            x = o.u_m - o.width_m / 2
            z = lo + o.z_m
            levels.update((z, z + o.height_m))
            cutter = md.Manifold.cube((o.width_m, 0.25, o.height_m)).translate(
                (x, 0, z)
            )
            require(overlap(b, cutter) <= 1e-6, o.id + " filled")
            volume -= o.width_m * 0.25 * o.height_m
        require(abs(mesh.volume - volume) <= 1e-6, "unexpected wall volume")
        cuts = sorted(levels)
        for start, stop in pairwise(cuts):
            z = (start + stop) / 2
            expected = profile
            for o in holes:
                if lo + o.z_m < z < lo + o.z_m + o.height_m:
                    expected = expected.difference(
                        box(o.u_m - o.width_m / 2, -1, o.u_m + o.width_m / 2, 0.26)
                    )
            same(section(mesh, z), expected, owner.id + " section")
    require(len(bodies) == 13, "missing components")
    reached = {next(iter(bodies))}
    edges = []
    for (i, a), (j, b) in combinations(bodies.items(), 2):
        require(overlap(a, b) <= 1e-6, "unintended overlap")
        if a.min_gap(b, 0.01) <= 0.001:
            edges.append((i, j))
    for _ in bodies:
        for i, j in edges:
            if i in reached or j in reached:
                reached.update((i, j))
    require(len(reached) == len(bodies), "disconnected")
    size = np.max(bounds, axis=(0, 1)) - np.min(bounds, axis=(0, 1))
    values = {
        "width": float(size[0]),
        "depth": float(size[1]),
        "height": float(size[2]),
        "volume": total,
        "storeys": 3,
        "windows": sum(o.kind == "window" for o in model.openings),
        "doors": sum(o.kind == "door" for o in model.openings),
    }
    checks = tuple(
        check(f.id, values[f.metric], f.expected, f.tolerance, f.severity)
        for f in facts.facts
    )
    require(all(c.passed or c.severity == "warning" for c in checks), "fact mismatch")
    values.update(footprint_iou=float(iou), contacts=len(edges), solids=len(bodies))
    return checks, tuple(Metric(id=k, value=v) for k, v in sorted(values.items()))


def verify(model, spec, facts):
    try:
        return inspect(model, spec, facts)[0]
    except ValueError as e:
        return (
            CheckResult(
                id="geometry",
                severity="error",
                passed=False,
                measured=None,
                expected=True,
                message=str(e),
                node_ids=(),
            ),
        )
