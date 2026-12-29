"""Semantic and binary handoffs. Geometry measurements belong to WP05."""

from dataclasses import dataclass
from hashlib import sha256
from typing import Annotated, Literal

import numpy as np
from pydantic import AfterValidator, Field, model_validator

from .base import (
    AXIS,
    BINARY_LIMIT,
    Box,
    Count,
    Digest,
    Document,
    Id,
    Index,
    Mat4,
    NormalizeZero,
    Positive,
    Record,
    Records,
    require,
    unique,
)
from .inputs import BuildingSpec, FixtureFacts, Frame, OpeningKind, Placement


class Slot(Placement):
    depth_m: Positive
    local_to_building: Mat4


class Opening(Record):
    id: Id
    wall_id: Id
    kind: OpeningKind
    slot: Slot


class SemanticNode(Record):
    id: Id
    parent_id: Id | None
    level: Annotated[int, Field(ge=0, le=5)]
    kind: Literal[
        "site",
        "zone",
        "storey",
        "facade",
        "roof_system",
        "wall",
        "window",
        "door",
        "roof",
        "solid",
        "cutter",
    ]
    mesh_ids: Annotated[tuple[Id, ...], AfterValidator(unique)]
    edge_id: Id | None = None


Channel = Annotated[float, Field(ge=0, le=1), NormalizeZero]


class Material(Record):
    id: Id
    rgb: tuple[Channel, Channel, Channel]


class MeshDescriptor(Record):
    id: Id
    node_id: Id
    material_id: Id
    vertex_count: Count
    face_count: Count
    vertices_hash: Digest
    faces_hash: Digest


PARENTS = {
    "site": (),
    "zone": ("site",),
    "storey": ("zone",),
    "facade": ("storey",),
    "roof_system": ("storey",),
    "wall": ("facade",),
    "window": ("facade",),
    "door": ("facade",),
    "roof": ("roof_system",),
    "solid": ("roof", "wall"),
    "cutter": ("window", "door"),
}


class Tree(Document):
    spec_hash: Digest
    nodes: Records[SemanticNode]

    @model_validator(mode="after")
    def tree(self):
        nodes = {n.id: n for n in self.nodes}
        children = {k: [] for k in nodes}
        require(sum(n.kind == "site" for n in self.nodes) == 1, "site root")
        unique(m for n in self.nodes for m in n.mesh_ids)
        for n in self.nodes:
            require(bool(n.mesh_ids) == (n.kind == "solid"), "mesh ownership")
            require((n.edge_id is not None) == (n.kind == "facade"), "facade edge")
            if n.kind == "site":
                require(n.level == 0 and n.parent_id is None, "root")
            else:
                p = nodes.get(n.parent_id)
                require(
                    p and p.level + 1 == n.level and p.kind in PARENTS[n.kind], "parent"
                )
                children[p.id].append(n.kind)
        for n in self.nodes:
            child = children[n.id]
            if n.kind in ("site", "wall", "roof", "window", "door", "roof_system"):
                require(len(child) == 1, "single child required")
            if n.kind == "facade":
                require(child.count("wall") == 1, "facade wall")
            if n.kind in ("zone", "storey"):
                require(child, "empty level")
        return self


class BuildingModel(Tree):
    materials: Records[Material]
    openings: Records[Opening]
    meshes: Records[MeshDescriptor]

    @model_validator(mode="after")
    def references(self):
        nodes = {n.id: n for n in self.nodes}
        require(
            0 < len(self.meshes) <= 256
            and sum((m.vertex_count + m.face_count) * 24 for m in self.meshes)
            <= BINARY_LIMIT,
            "mesh budget",
        )
        require(
            {m.id: m.node_id for m in self.meshes}
            == {k: n.id for n in self.nodes for k in n.mesh_ids},
            "mesh link",
        )
        require(
            {m.material_id for m in self.meshes} <= {m.id for m in self.materials},
            "material",
        )
        require(
            {o.id for o in self.openings}
            == {n.id for n in self.nodes if n.kind in ("door", "window")},
            "opening IDs",
        )
        unique(o.slot.id for o in self.openings)
        for o in self.openings:
            n = nodes[o.id]
            w = nodes.get(o.wall_id)
            facade = nodes[n.parent_id]
            require(
                w
                and w.kind == "wall"
                and w.parent_id == n.parent_id
                and n.kind == o.kind
                and facade.parent_id == o.slot.storey_id
                and facade.edge_id == o.slot.edge_id,
                "opening references",
            )
        return self

    def bind(self, spec: BuildingSpec, facts: FixtureFacts):
        facts.bind(spec)
        require(self.spec_hash == spec.digest(), "model binding")
        z = spec.zones[0]
        for kind, ids in [
            ("site", {spec.site.id}),
            ("zone", {z.id}),
            ("storey", {s.id for s in spec.storeys}),
        ]:
            require(
                {n.id for n in self.nodes if n.kind == kind} == ids, "tree identity"
            )
        require(
            [n.parent_id for n in self.nodes if n.kind == "roof_system"]
            == [spec.storeys[-1].id],
            "roof system",
        )
        facades = [(n.parent_id, n.edge_id) for n in self.nodes if n.kind == "facade"]
        require(
            set(unique(facades))
            == {
                (s.id, f"{z.id}_0_{i}")
                for s in spec.storeys
                for i in range(len(z.polygon.exterior))
            },
            "facade coverage",
        )
        require(len(self.openings) == len(facts.openings), "opening count")
        for actual, expected in zip(self.openings, facts.openings):
            slot = actual.slot
            require(
                (actual.id, actual.kind) == (expected.id, expected.kind)
                and all(
                    getattr(slot, k) == getattr(expected, k)
                    for k in Placement.model_fields
                    if k != "id"
                )
                and slot.depth_m == spec.wall_thickness_m
                and np.allclose(
                    slot.local_to_building, expected.transform(spec), rtol=0, atol=1e-12
                ),
                "slot binding",
            )


@dataclass(frozen=True, eq=False)
class MeshArrays:
    vertices: np.ndarray
    faces: np.ndarray

    def __post_init__(self):
        require(
            self.vertices.nbytes + self.faces.nbytes <= BINARY_LIMIT, "array budget"
        )
        for key, typ in (("vertices", "<f8"), ("faces", "<i8")):
            a = getattr(self, key)
            require(
                a.dtype.str == typ and a.ndim == 2 and a.shape[1] == 3, "array layout"
            )
            object.__setattr__(
                self, key, np.frombuffer(a.tobytes(), dtype=typ).reshape(a.shape)
            )
        require(
            np.isfinite(self.vertices).all()
            and (
                not self.faces.size
                or 0 <= self.faces.min() <= self.faces.max() < len(self.vertices)
            ),
            "invalid mesh",
        )


@dataclass(frozen=True)
class ModelBundle:
    model: BuildingModel
    arrays: tuple[tuple[str, MeshArrays], ...]

    def __post_init__(self):
        data = dict(self.arrays)
        require(len(data) == len(self.arrays) == len(self.model.meshes), "array keys")
        for m in self.model.meshes:
            require(m.id in data, "missing arrays")
            a = data[m.id]
            for values, count, digest in [
                (a.vertices, m.vertex_count, m.vertices_hash),
                (a.faces, m.face_count, m.faces_hash),
            ]:
                require(
                    len(values) == count
                    and sha256(values.tobytes()).hexdigest() == digest,
                    "array digest",
                )
        object.__setattr__(self, "arrays", tuple(sorted(data.items())))


class Mapping(Record):
    id: Id
    primitives: tuple[tuple[Id, Index, Index], ...]
    slot_bounds: Box | None


class AssetManifest(Tree):
    building_id: Id
    frame: Frame
    model_hash: Digest
    glb_path: Literal["asset.glb"]
    glb_hash: Digest
    axis_transform: Mat4
    bounds: Box
    compiler_version: str
    node_mapping: Records[Mapping]

    @model_validator(mode="after")
    def mapping(self):
        require(
            self.axis_transform == AXIS and len(self.nodes) == len(self.node_mapping),
            "axis or mapping",
        )
        unique((i, j) for m in self.node_mapping for _, i, j in m.primitives)
        for n, m in zip(self.nodes, self.node_mapping):
            require(
                n.id == m.id and set(n.mesh_ids) == {x[0] for x in m.primitives},
                "primitive ownership",
            )
            require(
                (m.slot_bounds is not None) == (n.kind in ("window", "door")),
                "slot bounds",
            )
        return self

    def bind(self, spec: BuildingSpec, model: BuildingModel, glb: bytes):
        require(
            self.building_id == spec.building_id
            and self.frame == spec.site.frame
            and self.spec_hash == model.spec_hash == spec.digest()
            and self.nodes == model.nodes
            and self.model_hash == model.digest()
            and 0 < len(glb) <= BINARY_LIMIT
            and sha256(glb).hexdigest() == self.glb_hash,
            "asset binding",
        )
