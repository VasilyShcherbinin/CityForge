"""Trusted input schemas and cross-document checks."""

import math
from typing import Annotated, Literal

from pydantic import AfterValidator, Field, model_validator
from shapely import Point
from shapely import Polygon as Shape

from .base import (
    IDENTITY,
    Count,
    Digest,
    Document,
    Id,
    Index,
    Mat4,
    Nonnegative,
    Positive,
    Real,
    Record,
    Records,
    Severity,
    Vec2,
    Vec3,
    require,
    unique,
)


def rotate(points):
    require(len(set(points)) == len(points), "repeated point")
    i = points.index(min(points))
    return points[i:] + points[:i]


Ring = Annotated[tuple[Vec2, ...], Field(min_length=3), AfterValidator(rotate)]


class Polygon(Record):
    exterior: Ring
    holes: Annotated[
        tuple[Ring, ...], AfterValidator(lambda rings: tuple(sorted(rings)))
    ]

    @model_validator(mode="after")
    def valid(self):
        shape = Shape(self.exterior, self.holes)
        require(
            shape.is_valid and shape.area > 0 and shape.exterior.is_ccw,
            "invalid polygon",
        )
        rings = [shape.exterior]
        for ring in shape.interiors:
            require(
                not ring.is_ccw and all(ring.disjoint(r) for r in rings),
                "hole winding or contact",
            )
            rings.append(ring)
        return self


class Frame(Record):
    crs: Literal["LOCAL"]
    vertical_datum: Literal["LOCAL"]
    origin: Vec3
    local_to_world: Mat4

    @model_validator(mode="after")
    def local(self):
        require(
            self.origin == (0, 0, 0) and self.local_to_world == IDENTITY,
            "non-local frame",
        )
        return self


class Site(Record):
    id: Id
    frame: Frame
    polygon: Polygon


class MassZone(Record):
    id: Id
    polygon: Polygon
    base_z: Real
    roof_z: Real
    roof_type: Literal["flat"]


class Storey(Record):
    id: Id
    zone_id: Id
    index: Index
    base_z: Real
    top_z: Real


class BuildingSpec(Document):
    building_id: Id
    revision: Count
    site: Site
    zones: tuple[MassZone]
    storeys: Annotated[tuple[Storey, ...], Field(min_length=1)]
    wall_thickness_m: Positive
    roof_thickness_m: Positive

    def core(self):
        return Shape(self.site.polygon.exterior).buffer(
            -self.wall_thickness_m, join_style="mitre", mitre_limit=1e6
        )

    @model_validator(mode="after")
    def assembly(self):
        z = self.zones[0]
        p = z.polygon
        require(p == self.site.polygon and not p.holes, "zone footprint")
        outer = Shape(p.exterior)
        inner = self.core()
        require(
            outer.equals(outer.convex_hull)
            and not inner.is_empty
            and inner.geom_type == "Polygon"
            and len(inner.exterior.coords) == len(p.exterior) + 1,
            "invalid offset",
        )
        unique([self.site.id, z.id, *(s.id for s in self.storeys)])
        base = z.base_z
        for i, s in enumerate(self.storeys):
            require(
                s.zone_id == z.id and s.index == i and s.base_z == base < s.top_z,
                "invalid band",
            )
            base = s.top_z
        require(
            base == z.roof_z and base - self.roof_thickness_m > self.storeys[-1].base_z,
            "roof",
        )
        return self


class Fact(Record):
    id: Id
    target_id: Id
    metric: Literal["width", "depth", "height", "storeys", "windows", "doors", "volume"]
    unit: Literal["m", "m3", "count"]
    expected: int | Real
    tolerance: Nonnegative
    authority: Literal["synthetic"]
    severity: Severity

    @model_validator(mode="after")
    def units(self):
        count = self.metric in ("storeys", "windows", "doors")
        require(
            self.unit
            == ("count" if count else "m3" if self.metric == "volume" else "m"),
            "wrong unit",
        )
        if count:
            require(
                type(self.expected) is int
                and self.expected >= 0
                and self.tolerance == 0,
                "count",
            )
        else:
            require(self.expected > 0, "dimension")
            object.__setattr__(self, "expected", float(self.expected))
        return self


OpeningKind = Literal["window", "door"]


class Placement(Record):
    id: Id
    storey_id: Id
    edge_id: Id
    u_m: Positive
    z_m: Nonnegative
    width_m: Positive
    height_m: Positive

    def transform(self, spec):
        z = spec.zones[0]
        ring = z.polygon.exterior
        edges = {
            f"{z.id}_0_{i}": (p, ring[(i + 1) % len(ring)]) for i, p in enumerate(ring)
        }
        require(self.edge_id in edges, "unknown edge")
        a, b = edges[self.edge_id]
        length = math.dist(a, b)
        x, y = ((v - u) / length for u, v in zip(a, b))
        s = next((s for s in spec.storeys if s.id == self.storey_id), None)
        require(s is not None, "unknown storey")
        bottom = s.base_z + self.z_m
        require(
            bottom + self.height_m < min(s.top_z, z.roof_z - spec.roof_thickness_m),
            "head",
        )
        core = spec.core()
        for u in (self.u_m - self.width_m / 2, self.u_m + self.width_m / 2):
            require(0 < u < length, "jamb")
            px = a[0] + x * u - y * spec.wall_thickness_m
            py = a[1] + y * u + x * spec.wall_thickness_m
            require(
                core.distance(Point(px, py)) < 1e-9
                and min(math.dist((px, py), q) for q in core.exterior.coords) > 1e-9,
                "corner",
            )
        return (
            (x, -y, 0.0, a[0] + x * self.u_m),
            (y, x, 0.0, a[1] + y * self.u_m),
            (0.0, 0.0, 1.0, bottom),
            (0.0, 0.0, 0.0, 1.0),
        )


class ExpectedOpening(Placement):
    kind: OpeningKind

    @model_validator(mode="after")
    def sill(self):
        require((self.kind == "door") == (self.z_m == 0), "sill")
        return self


class FixtureFacts(Document):
    building_id: Id
    spec_hash: Digest
    facts: Records[Fact]
    openings: Records[ExpectedOpening]

    def bind(self, spec: BuildingSpec):
        require(
            self.spec_hash == spec.digest() and self.building_id == spec.building_id,
            "facts binding",
        )
        for f in self.facts:
            require(f.target_id == spec.building_id, "unknown fact target")
            if f.metric in ("storeys", "windows", "doors"):
                n = (
                    len(spec.storeys)
                    if f.metric == "storeys"
                    else sum(o.kind + "s" == f.metric for o in self.openings)
                )
                require(n == f.expected, "schedule count")
        for i, o in enumerate(self.openings):
            o.transform(spec)
            for b in self.openings[:i]:
                if (o.storey_id, o.edge_id) == (b.storey_id, b.edge_id):
                    require(
                        abs(o.u_m - b.u_m) > (o.width_m + b.width_m) / 2
                        or o.z_m > b.z_m + b.height_m
                        or b.z_m > o.z_m + o.height_m,
                        "opening contact",
                    )


class Camera(Record):
    id: Id
    eye: Vec3
    target: Vec3
    up: Vec3
    projection: Literal["orthographic"]
    horizontal_span_m: Positive
    resolution: tuple[Count, Count]

    def image_up(self):
        d = math.dist(self.target, self.eye)
        require(d > 0 and math.isfinite(d), "camera direction")
        axis = tuple((a - b) / d for a, b in zip(self.target, self.eye))
        dot = sum(a * b for a, b in zip(self.up, axis))
        up = tuple(a - dot * b for a, b in zip(self.up, axis))
        n = math.hypot(*up)
        require(n > 1e-12 * math.hypot(*self.up), "camera up")
        return tuple(a / n for a in up)

    @model_validator(mode="after")
    def direction(self):
        self.image_up()
        return self


class CameraSet(Document):
    building_id: Id
    spec_hash: Digest
    cameras: Records[Camera]
    settings_id: Id

    def bind(self, spec: BuildingSpec, settings_id: str):
        require(
            self.cameras
            and self.spec_hash == spec.digest()
            and self.building_id == spec.building_id
            and self.settings_id == settings_id,
            "camera binding",
        )
