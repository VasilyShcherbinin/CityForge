"""Fixture SDK. Assembly owns all solids and semantic identifiers."""

from dataclasses import dataclass, field
from hashlib import sha256

import numpy as np

from cityforge import geometry as g
from cityforge.contracts import BuildingModel, BuildingSpec, ModelBundle
from cityforge.contracts.assets import (
    Material,
    MeshDescriptor,
    Opening,
    SemanticNode,
    Slot,
)
from cityforge.contracts.base import IDENTITY, require
from cityforge.contracts.inputs import ExpectedOpening, Placement, Polygon


@dataclass
class Building:
    spec: BuildingSpec
    _slots: dict = field(default_factory=dict)
    _openings: list = field(default_factory=list)
    _sealed: bool = False


def assemble(spec):
    return Building(BuildingSpec.model_validate(spec))


def wall_slot(building, storey_id, edge_id, *, u_m, z_m, width_m, height_m):
    require(not building._sealed, "sealed")
    placement = Placement(
        id=f"slot_{len(building._slots)}",
        storey_id=storey_id,
        edge_id=edge_id,
        u_m=u_m,
        z_m=z_m,
        width_m=width_m,
        height_m=height_m,
    )
    slot = Slot(
        **placement.model_dump(),
        depth_m=building.spec.wall_thickness_m,
        local_to_building=placement.transform(building.spec),
    )
    building._slots[slot.id] = slot
    return slot


def wall_id(slot):
    return f"wall_{slot.storey_id}_{slot.edge_id}"


def add_opening(building, slot, *, opening_id, kind):
    require(
        not building._sealed and building._slots.get(slot.id) is slot,
        "foreign or sealed slot",
    )
    ExpectedOpening(**slot.model_dump(include=set(Placement.model_fields)), kind=kind)
    for o in building._openings:
        require(o.id != opening_id, "duplicate opening")
        b = o.slot
        if wall_id(b) == wall_id(slot):
            require(
                abs(slot.u_m - b.u_m) > (slot.width_m + b.width_m) / 2 + 1e-12
                or max(slot.z_m, b.z_m)
                > min(slot.z_m + slot.height_m, b.z_m + b.height_m) + 1e-12,
                "touching slots",
            )
    building._openings.append(
        Opening(id=opening_id, kind=kind, slot=slot, wall_id=wall_id(slot))
    )
    return opening_id


def inset(ring, t):
    # Intersection of adjacent offset lines, preserving the outer corner indices.
    xy = np.array(ring)
    edges = np.roll(xy, -1, axis=0) - xy
    normals = edges[:, ::-1] * [-1, 1] / np.linalg.norm(edges, axis=1)[:, None]
    return [
        tuple(p + np.linalg.solve(normals[[i - 1, i]], [t, t]))
        for i, p in enumerate(xy)
    ]


def prism(profile, base, height):
    m = np.array(IDENTITY)
    m[2, 3] = base
    return g.transform(g.extrude(profile, height), m)


def carve(body, o):
    s = o.slot
    margin = 1e-5
    drop = margin if o.kind == "door" else 0
    cut = g.box((s.width_m, s.depth_m + 2 * margin, s.height_m + drop))
    m = np.array(s.local_to_building)
    m[:3, 3] += m[:3, :3] @ [-s.width_m / 2, -margin, -drop]
    return g.difference(body, g.transform(cut, m))


def finalize(building):
    require(not building._sealed, "sealed")
    spec = building.spec
    zone = spec.zones[0]
    nodes, meshes, arrays = [], [], []

    def node(key, parent, level, kind, edge=None, ids=()):
        nodes.append(
            SemanticNode(
                id=key,
                parent_id=parent,
                level=level,
                kind=kind,
                edge_id=edge,
                mesh_ids=ids,
            )
        )

    def attach(parent, solid):
        name = "mesh_" + parent
        leaf = "solid_" + parent
        node(leaf, parent, 5, "solid", ids=(name,))
        a = g.to_mesh(solid)
        arrays.append((name, a))
        meshes.append(
            MeshDescriptor(
                id=name,
                node_id=leaf,
                material_id="limestone",
                vertex_count=len(a.vertices),
                face_count=len(a.faces),
                vertices_hash=sha256(a.vertices.tobytes()).hexdigest(),
                faces_hash=sha256(a.faces.tobytes()).hexdigest(),
            )
        )

    node(spec.site.id, None, 0, "site")
    node(zone.id, spec.site.id, 1, "zone")
    ring = zone.polygon.exterior
    inner = inset(ring, spec.wall_thickness_m)
    underside = zone.roof_z - spec.roof_thickness_m
    for band in spec.storeys:
        node(band.id, zone.id, 2, "storey")
        for i, p in enumerate(ring):
            j = (i + 1) % len(ring)
            edge = f"{zone.id}_0_{i}"
            side = f"{band.id}_{edge}"
            facade = "facade_" + side
            wall = "wall_" + side
            node(facade, band.id, 3, "facade", edge)
            node(wall, facade, 4, "wall")
            profile = Polygon(exterior=(p, ring[j], inner[j], inner[i]), holes=())
            body = prism(profile, band.base_z, min(underside, band.top_z) - band.base_z)
            for o in sorted(building._openings, key=lambda o: o.slot.u_m):
                if o.wall_id == wall:
                    body = carve(body, o)
                    node(o.id, facade, 4, o.kind)
                    node("cut_" + o.id, o.id, 5, "cutter")
            attach(wall, body)
    node("top", spec.storeys[-1].id, 3, "roof_system")
    node("roof", "top", 4, "roof")
    attach("roof", prism(zone.polygon, underside, spec.roof_thickness_m))
    model = BuildingModel(
        schema_version="1.0",
        spec_hash=spec.digest(),
        nodes=tuple(nodes),
        materials=(Material(id="limestone", rgb=(0.72, 0.72, 0.72)),),
        meshes=tuple(meshes),
        openings=tuple(building._openings),
    )
    result = ModelBundle(model, tuple(arrays))
    building._sealed = True
    return result
