"""Drape the expanded Southampton scene in metres above Ordnance Datum Newlyn."""

import itertools
from hashlib import sha256

import numpy as np
import shapely as sh
import trimesh
from scipy import ndimage

from .district import BASE, ROOT, polygons

DATA = ROOT / "elevation/terrain.npz"
STEP = 8
WEST, NORTH = -2240, 1600


class Terrain:
    """North-first elevation lattice, split NW to SE in every cell."""

    def __init__(self, water, pitch):
        with np.load(DATA) as f:
            raw = f["cm"].astype(float) / 100
        if raw.shape != (2060, 3440):
            raise ValueError("Unexpected DTM extent")
        # Reject water returns and low foreshore cells on the vertical quay edges.
        # Extend dry heights under the water only to interpolate up to the cut.
        # The EA shoreline and mapped quay edge differ by a few cells.
        inland_cut = water.buffer(2)
        sh.prepare(inland_cut)
        y, x = np.ogrid[: raw.shape[0], : raw.shape[1]]
        wet = sh.contains_xy(inland_cut, WEST + x + 0.5, NORTH - y - 0.5)
        marina = (abs(WEST + x) < 210) & (abs(NORTH - y) < 180)
        bad = wet | (raw < 0.35) | (marina & (raw < 2.6))
        nearest = ndimage.distance_transform_edt(
            bad, return_distances=False, return_indices=True
        )
        raw[bad] = raw[tuple(nearest[:, bad])]
        # A narrow Gaussian removes residual objects without flattening entire blocks.
        smooth = ndimage.gaussian_filter(raw, 1.6)
        r, c = np.mgrid[0 : raw.shape[0] + STEP : STEP, 0 : raw.shape[1] + 1 : STEP]
        self.grid = ndimage.map_coordinates(
            smooth, [r - 0.5, c - 0.5], order=1, mode="nearest"
        )
        # Preserve the level playing surface inside the stadium bowl.
        field = sh.contains_xy(pitch.buffer(10), WEST + c, NORTH - r)
        self.grid[field] = np.median(self.grid[field])
        self.grid = np.round(self.grid, 2)

    def segment(self, line):
        """Insert every terrain facet crossing along a quay edge."""
        coords = np.array(line.coords)
        result = []
        for a, b in itertools.pairwise(coords):
            fractions = {0.0}
            for axis in ([1, 0], [0, 1], [1, 1]):
                start, end = a @ axis / STEP, b @ axis / STEP
                for k in range(
                    int(np.floor(min(start, end))) + 1, int(np.ceil(max(start, end)))
                ):
                    fractions.add((k - start) / (end - start))
            result.extend(a + t * (b - a) for t in sorted(fractions))
        return sh.LineString([*result, coords[-1]])

    def __call__(self, xy):
        xy = np.asarray(xy)
        u = np.clip((xy[..., 0] - WEST) / STEP, 0, self.grid.shape[1] - 1)
        v = np.clip((NORTH - xy[..., 1]) / STEP, 0, self.grid.shape[0] - 1)
        i = np.minimum(u.astype(int), self.grid.shape[1] - 2)
        j = np.minimum(v.astype(int), self.grid.shape[0] - 2)
        u, v = u - i, v - j
        z = self.grid
        return (
            (1 - np.maximum(u, v)) * z[j, i]
            + np.minimum(u, v) * z[j + 1, i + 1]
            + np.maximum(u - v, 0) * z[j, i + 1]
            + np.maximum(v - u, 0) * z[j + 1, i]
        )


def _partition(points, axis):
    """Clip batches of convex polygons at parallel grid lines, keeping winding.

    Pad each open ring to eight vertices with copies of its first point. A triangle
    clipped to a rectangular cell needs at most seven. The diagonal cuts reduce
    that bound to six. Delaying triangulation avoids slivers on long roads.
    """
    finished = []
    while len(points):
        d = points @ axis / STEP
        lo = np.floor(d.min(axis=1) + 1e-8)
        hi = np.ceil(d.max(axis=1) - 1e-8)
        split = hi - lo > 1
        finished.append(points[~split])
        if not split.any():
            break
        p = points[split]
        dist = d[split] - np.floor((lo[split] + hi[split]) / 2)[:, None]
        dist[abs(dist) < 1e-8] = 0
        q = np.roll(p, -1, axis=1)
        following = np.roll(dist, -1, axis=1)
        edge = dist * following < 0
        hit = (
            p[edge]
            + (q[edge] - p[edge])
            * (dist[edge] / (dist[edge] - following[edge]))[:, None]
        )
        real = np.any(p != q, axis=2)
        parts = []
        for side in (-1, 1):
            keep = (dist * side >= 0) & real
            end = np.cumsum(keep.astype(int) + edge, axis=1)
            out = np.empty_like(p)
            row, col = np.nonzero(keep)
            out[row, (end - 1 - edge)[keep]] = p[keep]
            row, col = np.nonzero(edge)
            out[row, end[edge] - 1] = hit
            row, col = np.nonzero(np.arange(8) >= end[:, -1, None])
            out[row, col] = out[row, 0]
            parts.append(out)
        points = np.concatenate(parts)
    return np.concatenate(finished)


def cut(triangles):
    """Split horizontal sheets at the same three sets of lines as the terrain."""
    points = triangles[:, [0, 1, 2, 0, 0, 0, 0, 0]].copy()
    for axis in ([1, 0], [0, 1], [1, 1]):
        points = _partition(points, axis)
    return np.concatenate(
        [
            p[:, [0, k - 1, k]]
            for k in range(2, 8)
            if len(p := points[np.any(points[:, k] != points[:, 0], axis=1)])
        ]
    )


def drape(mesh, ground):
    """Subdivide one or more sheets with distinct paving heights/colours."""
    v = mesh.vertices
    level = v[mesh.faces[:, 0], 1]
    colors = mesh.visual.vertex_colors
    pieces = []
    for z in np.unique(level):
        faces = mesh.faces[level == z]
        xy = v[faces][:, :, [0, 2]] * [1, -1]
        triangles = cut(xy)
        xy = triangles.reshape(-1, 2).astype("float32")
        # Index shared grid vertices before writing the GLB.
        _, ids, remap = np.unique(
            xy.view("uint64").ravel(), return_index=True, return_inverse=True
        )
        xy = xy[ids].astype(float)
        vertices = np.column_stack((xy[:, 0], ground(xy) + z - BASE, -xy[:, 1]))
        pieces.append(
            trimesh.Trimesh(
                vertices,
                remap.reshape(-1, 3),
                vertex_colors=np.tile(colors[faces[0, 0]], (len(vertices), 1)),
                process=False,
            )
        )
    return trimesh.util.concatenate(pieces)


SHEETS = {
    "Land",
    "Grass",
    "Roads",
    "Paths",
    "Railway",
    "Car_Parks",
    "Promenade",
    "Precinct",
}


def furniture(mesh, ground, name):
    v = mesh.vertices
    shift = ground(v[:, [0, 2]] * [1, -1]) - BASE
    if name == "Quays":
        # Tidal markings and the foot of the sea wall stay at water level.
        shift *= np.clip((v[:, 1] - 0.65) / 1.6, 0, 1)
    v[:, 1] += shift


def site_datum(site, ground):
    rings = [
        np.array(r.segmentize(2).coords)
        for p in polygons(site)
        for r in (p.exterior, *p.interiors)
    ]
    return round(float(np.median(ground(np.vstack(rings)))), 2)


def place(scene, report, ground, by_id):
    """Translate building meshes rigidly, after relative roof-height checks."""
    from cityforge.scene.details import Assembly

    rows = report["buildings"] + report["extension"]
    offsets = {
        name: np.zeros(len(scene.geometry[name].vertices))
        for name in {k for r in rows for k in r["faces"]}
    }
    bases = Assembly()
    bases.group = "Foundations"
    count = 0
    for row in rows:
        site = by_id[row["id"]][0]
        rings = [
            np.array(r.segmentize(2).coords)
            for p in polygons(site)
            for r in (p.exterior, *p.interiors)
        ]
        samples = ground(np.vstack(rings))
        z = round(float(np.median(samples)), 2)
        if row["model"] == "St Mary’s Stadium":
            z = float(ground(by_id["way/497396512"][0].centroid.coords[0]))
        row["ground"] = z
        row["eye_ground"] = round(float(ground(row["eye"])), 2)
        for name, (lo, hi) in row["faces"].items():
            offsets[name][scene.geometry[name].faces[lo:hi]] = z - BASE
        # A solid plinth would seal the Bargate passages. Keep those open.
        if row["model"] in {"Bargate", "Wyndham Court"}:
            continue
        start = count
        for ring in rings:
            levels = ground(ring)
            low = np.minimum(levels - 0.35, z - 0.1)
            a = np.column_stack([ring, low])
            b = np.column_stack([ring, np.full(len(ring), z)])
            ids = np.flatnonzero(
                (np.minimum(levels[:-1], levels[1:]) < z)
                & (np.linalg.norm(np.diff(ring, axis=0), axis=1) > 0.002)
            )
            if not len(ids):
                continue
            vertices = np.stack(
                [a[ids], a[ids + 1], b[ids + 1], b[ids]], axis=1
            ).reshape(-1, 3)
            faces = (
                4 * np.arange(len(ids))[:, None, None]
                + np.array([[0, 1, 2], [0, 2, 3]])
            ).reshape(-1, 3)
            bases.put(vertices, faces, (145, 136, 120))
            count += len(faces)
        if count > start:
            row["faces"]["Foundations"] = [start, count]
    for name, delta in offsets.items():
        scene.geometry[name].vertices[:, 1] += delta
    mesh = bases.scene().geometry["Foundations"]
    scene.add_geometry(mesh, node_name="Foundations", geom_name="Foundations")
    ship = scene.geometry["Lightship"]
    ship.vertices[:, 1] += ground(ship.bounds.mean(axis=0)[[0, 2]] * [1, -1]) - BASE
    report["inputs"]["elevation/terrain.npz"] = sha256(DATA.read_bytes()).hexdigest()
    report["terrain"] = {
        "datum": "ODN",
        "step": STEP,
        "west": WEST,
        "north": NORTH,
        "water": 0,
        "cm": np.rint(ground.grid * 100).astype(int).tolist(),
    }
