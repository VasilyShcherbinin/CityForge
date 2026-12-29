"""Build a piecewise-linear roof on a projected polygon with vertical sides."""

from dataclasses import dataclass

import numpy as np
import shapely
import trimesh
from scipy.spatial import Delaunay, cKDTree

from cityforge.contracts.base import require


@dataclass
class Surface:
    triangulation: Delaunay
    heights: np.ndarray
    roof: np.ndarray
    perimeter: np.ndarray

    def predict(self, points):
        tri = self.triangulation
        indices = tri.find_simplex(points)
        require(
            np.isin(indices, self.roof).all(), "sample outside triangulated footprint"
        )
        matrix = tri.transform[indices]
        uv = np.einsum("ijk,ik->ij", matrix[:, :2], points - matrix[:, 2])
        weights = np.column_stack([uv, 1 - uv.sum(axis=1)])
        return (weights * self.heights[tri.simplices[indices]]).sum(axis=1)

    def mesh(self):
        xy = self.triangulation.points
        n = len(xy)
        top = self.triangulation.simplices[self.roof]
        i, j = self.perimeter.T
        faces = np.vstack(
            [
                top,
                top[:, ::-1] + n,
                np.column_stack([i + n, j + n, j]),
                np.column_stack([i + n, j, i]),
            ]
        )
        vertices = np.column_stack(
            [np.vstack([xy, xy]), np.r_[self.heights, np.zeros(n)]]
        )
        result = trimesh.Trimesh(vertices, faces, process=False)
        require(result.is_volume and result.body_count == 1, "invalid solid")
        return result


def triangulate(plan, interior):
    """Refine constrained edges missing from the Delaunay triangulation."""
    rings = [
        np.asarray(r.coords[:-1])
        for r in shapely.get_rings(
            shapely.segmentize(shapely.orient_polygons(plan), 1.0)
        )
    ]
    points = np.vstack([interior, *rings])
    start = len(interior)
    edges = []
    for ring in rings:
        ids = np.arange(start, start + len(ring))
        edges.extend(zip(ids, np.roll(ids, -1)))
        start += len(ring)
    for _ in range(10):
        tri = Delaunay(points)
        pairs = set()
        for a, b, c in tri.simplices:
            pairs.update(((a, b), (b, c), (c, a)))
        missing = [
            (a, b) for a, b in edges if (a, b) not in pairs and (b, a) not in pairs
        ]
        if not missing:
            centroids = points[tri.simplices].mean(axis=1)
            roof = np.flatnonzero(shapely.contains_xy(plan, *centroids.T))
            p, q, r = points[tri.simplices[roof]].transpose(1, 0, 2)
            area = np.linalg.det(np.stack([q - p, r - p], axis=1)).sum() / 2
            require(
                np.isclose(area, plan.area, rtol=1e-8),
                "roof area differs from footprint",
            )
            return tri, roof, np.asarray(edges)
        for a, b in missing:
            edges.remove((a, b))
            edges.extend([(a, len(points)), (len(points), b)])
            points = np.vstack([points, (points[a] + points[b]) / 2])
    raise ValueError("cannot preserve outline")


def fit(plan, xy, heights):
    """Use only supplied training cells. Drop ground returns and avoid mixed edge cells."""
    valid = (heights >= 2) & shapely.contains_xy(plan.buffer(-0.6), *xy.T)
    require(valid.sum() >= 12, "insufficient roof support")
    points = xy[valid]
    values = heights[valid]
    tree = cKDTree(points)
    distances, near = tree.query(points, k=6)
    # Smooth decimetre noise without averaging across large roof steps.
    differences = values[near] - values[:, None]
    weights = np.exp(-0.5 * ((differences / 0.6) ** 2 + (distances / 1.25) ** 2))
    filtered = values + (differences * weights).sum(axis=1) / weights.sum(axis=1)
    tri, roof, edges = triangulate(plan, points)
    distances, indices = tree.query(tri.points[len(points) :], k=3)
    require(distances[:, 0].max() <= 5, "unsupported footprint boundary")
    boundary = np.median(filtered[indices], axis=1)
    return Surface(tri, np.r_[filtered, boundary], roof, edges)
