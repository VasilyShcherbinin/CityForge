"""Local-metre envelope solids for a single building, independent of v0.1's fixture.

Adjacent zones may share faces. Raised zones require support over their entire
footprint from flat roofs. Boundaries do not move to resolve overlaps or gaps.
"""

from itertools import combinations
from math import isclose
from typing import Literal

import numpy as np
from pydantic import model_validator
from shapely import Polygon as Plan
from shapely import union_all

from cityforge import geometry as g
from cityforge.contracts import MeshArrays
from cityforge.contracts.base import Id, Positive, Real, Record, require, unique
from cityforge.contracts.inputs import Polygon


class Roof(Record):
    """A flat slab (default thickness 0.2 m) or a symmetric gable.

    The ridge runs counterclockwise from local +X in degrees, halfway
    between the transverse extremes of the footprint. The slopes extend
    down to eave_z at those extremes. Other edges clip the gable vertically.
    """

    kind: Literal["flat", "gable"]
    rise_m: Positive | None = None
    ridge_deg: Real | None = None

    @model_validator(mode="after")
    def compatible(self):
        if self.kind == "flat":
            require(self.ridge_deg is None, "a flat roof has no ridge")
        else:
            require(
                self.rise_m is not None and self.ridge_deg is not None,
                "a gable needs an explicit rise and ridge direction",
            )
        return self

    @property
    def height(self) -> float:
        return self.rise_m if self.rise_m is not None else 0.2


class Zone(Record):
    id: Id
    footprint: Polygon
    base_z: Real
    eave_z: Real
    roof: Roof

    @model_validator(mode="after")
    def heights(self):
        require(
            self.base_z < self.eave_z < self.top_z and np.isfinite(self.top_z),
            "invalid zone heights",
        )
        return self

    @property
    def top_z(self):
        return self.eave_z + self.roof.height


def _same_level(a: float, b: float) -> bool:
    # Allow arithmetic roundoff when a declared base meets eave + slab.
    return isclose(a, b, rel_tol=0, abs_tol=1e-10)


def _validate(zones):
    require(zones, "expected at least one zone")
    unique(zone.id for zone in zones)
    plans = {z.id: Plan(z.footprint.exterior, z.footprint.holes) for z in zones}
    ground = min(z.base_z for z in zones)
    for a, b in combinations(zones, 2):
        lower = max(a.base_z, b.base_z)
        upper = min(a.top_z, b.top_z)
        if lower < upper and not _same_level(lower, upper):
            # Reserve the whole prism to the highest ridge. Nested and
            # intersecting roofs require an explicit valley design.
            require(
                plans[a.id].intersection(plans[b.id]).area == 0,
                f"overlap between {a.id} and {b.id}",
            )
    for z in zones:
        if not _same_level(z.base_z, ground):
            supports = [
                plans[s.id]
                for s in zones
                if s.roof.kind == "flat"
                and s.base_z < z.base_z
                and _same_level(s.top_z, z.base_z)
            ]
            require(
                union_all(supports).covers(plans[z.id]),
                f"{z.id} must be supported by flat roofs",
            )
    require(
        union_all(list(plans.values())).geom_type == "Polygon", "disconnected zones"
    )


def _lift(body: g.Solid, z: float):
    matrix = np.eye(4)
    matrix[2, 3] = z
    return g.transform(body, matrix)


def _roof(zone: Zone) -> g.Solid:
    profile = zone.footprint
    roof = zone.roof
    if roof.kind == "flat":
        return g.extrude(profile, roof.height)

    # Project into ridge/transverse axes, then clip one long triangular
    # prism by the original profile. This preserves concavities and holes.
    theta = np.radians(roof.ridge_deg % 180)
    along = np.array([np.cos(theta), np.sin(theta)])
    across = np.array([-along[1], along[0]])
    points = np.asarray(profile.exterior)
    lengths = points @ along
    widths = points @ across
    centre = (widths.max() + widths.min()) / 2
    half = np.ptp(widths) / 2
    basis = np.eye(4)
    basis[:2, 0] = across
    basis[:3, 1] = [0, 0, 1]
    basis[:3, 2] = [*along, 0]
    basis[:2, 3] = centre * across + (lengths.min() - 1) * along
    wedge = Polygon(exterior=((-half, 0.0), (half, 0.0), (0.0, roof.height)), holes=())
    cutter = g.transform(g.extrude(wedge, np.ptp(lengths) + 2), basis)
    return g.intersection(g.extrude(profile, roof.height + 1), cutter)


def assemble(zones: tuple[Zone, ...]) -> dict[str, MeshArrays]:
    """Produce two closed envelope meshes per zone, in stable ID order."""
    ordered = sorted((Zone.model_validate(z) for z in zones), key=lambda z: z.id)
    _validate(ordered)
    meshes = {}
    for z in ordered:
        body = _lift(g.extrude(z.footprint, z.eave_z - z.base_z), z.base_z)
        cap = _lift(_roof(z), z.eave_z)
        if cap.is_empty or cap.volume <= 0:
            raise g.GeometryError(f"collapsed roof for {z.id}")
        meshes[z.id + "_body"] = g.to_mesh(body)
        meshes[z.id + "_roof"] = g.to_mesh(cap)
    return meshes


def example_zones() -> tuple[Zone, ...]:
    """A gabled hall with a return wing and low, flat-roofed entrance."""

    def zone(name, points, height, roof):
        return Zone(
            id=name,
            footprint=Polygon(exterior=points, holes=()),
            base_z=0,
            eave_z=height,
            roof=roof,
        )

    return (
        zone(
            "hall",
            ((0, 0), (13, 0), (13, 8), (0, 8)),
            6,
            Roof(kind="gable", rise_m=3, ridge_deg=0),
        ),
        zone(
            "wing",
            ((13, 3), (19, 3), (19, 12), (13, 12)),
            4,
            Roof(kind="gable", rise_m=2, ridge_deg=90),
        ),
        zone("porch", ((13, 0), (17, 0), (17, 3), (13, 3)), 3, Roof(kind="flat")),
    )
