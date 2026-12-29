"""Stepped Ocean Village roofs from mapped wings and observed height bands.

See studies/ocean-village/towers.md for the manual section directions, measured
residuals, caveats and the three buildings for which these assumptions apply.
"""

import itertools

import numpy as np
import shapely as sh

from .review import cells
from .tower_faces import elevation


def _zone(p, origin, axis, u0=-150, u1=150, v0=-150, v1=150):
    """Intersect a street-aligned rectangular strip with the mapped plan."""
    u = np.asarray(axis) / np.linalg.norm(axis)
    v = np.array([-u[1], u[0]])
    zone = sh.Polygon(
        [origin + a * u + b * v for a, b in [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]]
    )
    return p.intersection(zone)


def _plans(p, name):
    if name == "Moresby Tower":
        # Northern wing, full-height centre and highest south-facing strip.
        origin = (-150, 90)
        axis = (1, -0.065)
        return [
            p,
            _zone(p, origin, axis, v1=5),
            _zone(p, origin, axis, u0=-14, u1=12, v1=-6),
        ]
    if name == "Hawkins Tower":
        # Low southern edge. The tall diagonal bar runs on the southwest side.
        origin = (-118, 116)
        axis = (0.77, 0.64)
        return [
            p,
            _zone(p, origin, axis, v0=-6.4),
            _zone(p, origin, axis, u1=-1.4, v0=-6.4, v1=5.6),
        ]
    if name == "Alexandra Quay":
        # South block, centre, short connecting terrace and angled northeast block.
        origin = (-163, 43)
        axis = (0.72, 0.69)
        crown = _zone(p, origin, axis, u0=1.4, v0=-8.1, v1=5.55)
        link = _zone(p, origin, axis, u0=-7, u1=2, v0=-3, v1=5)
        return [p, _zone(p, (-165, 0), (1, -0.027), v0=-2), link.union(crown), crown]
    raise ValueError("No observed plateaus for " + name)


def plateaus(p, h, tags, raster):
    """Return successive floor plates with cumulative heights and floor counts."""
    plans = _plans(p, tags["name"])
    x, y, z = cells(p, raster)
    total = int(tags["building:levels"])
    mask = np.isfinite(z) & (z > 0) & (z <= h + 4)
    plates = []
    previous = 0
    for k, (plan, next_plan) in enumerate(itertools.pairwise(plans)):
        exposed = plan.difference(next_plan)
        samples = z[mask & sh.contains_xy(exposed, x, y)]
        if len(samples) < 8:
            raise ValueError("Insufficient tower samples")
        # Refit the median within a one-and-a-half-storey band around
        # the initial plateau. It suppresses isolated ground returns.
        centre = np.median(samples)
        inliers = samples[np.abs(samples - centre) <= 1.5 * h / total]
        if len(inliers) < 8:
            raise ValueError("No coherent plateau")
        height = round(float(np.median(inliers)), 2)
        remaining = len(plans) - k - 1
        floors = min(total - remaining, max(previous + 1, round(total * height / h)))
        if height >= h or (plates and height <= plates[-1][1]):
            raise ValueError("Non-increasing tower plateaus")
        plates.append((plan, height, floors))
        previous = floors
    return [*plates, (plans[-1], h, total)]


def tower(m, p, h, tags, raster):
    """Add tiers and wrap each in its building-specific waterfront elevation."""
    from .district import BASE, polygons, sheet

    previous = 0.0
    count = 0
    for plan, height, levels in plateaus(p, h, tags, raster):
        for part in polygons(plan):
            elevation(
                m,
                part,
                BASE + previous,
                height - previous,
                count,
                levels - count,
                tags["name"],
            )
            m.group = "Roofs"
            sheet(m, part, BASE + height, (136, 137, 137))
        previous = height
        count = levels
