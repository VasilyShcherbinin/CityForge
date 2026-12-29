# v0.1 interface freeze · schema 1.0

The design direction is approved. The [wall trial](08-trial-results.md) passed. The [WP01 record](09-contract-freeze.md) captures the tested wire format. This document governs the offline fixture path only. Use the checked-in schemas and stage examples. [04](04-v0.1-plan.md) defines measurements and [05](05-risks-and-libraries.md) records decisions.

## Values and identity

Use frozen Pydantic v2 records, immutable nested tuples, strict types, finite numbers and forbidden extra fields. Each JSON document has schema_version "1.0" at its root. Reject duplicate keys before parsing. IDs are case-sensitive ASCII letters, digits, underscore and hyphen, unique within their collection. Resolve every reference within the same bundle. No unknown values in fixture geometry.

Hash validated documents with SHA-256 as lowercase hex over UTF-8 JSON, sorted keys, no whitespace or trailing newline, ensure_ascii false. Use pinned CPython json.dumps with separators (",",":") and allow_nan false after type normalization. Normalize real fields to float, signed zero to 0.0. Keep integers distinct. Sort unordered collections by ID. Preserve geometric, matrix and triangle order. Never include a document's own digest inside it. Compare raw file hashes for integrity separately from canonical content hashes. Exclude paths outside the run, durations and timestamps from repeatability comparisons.

Vec2 and Vec3 are fixed tuples of real coordinates in metres. Mat4 is four rows of four reals applied to column vectors with affine last row (0,0,0,1). Directions are unitless. Box is (min:Vec3,max:Vec3) in building space unless labelled otherwise. Ring is an unclosed tuple of at least three distinct Vec2, simple, exterior CCW, holes CW, rotated to the lexicographically least vertex. Reject repeated points, zero area, invalid nesting and touching rings. Polygon is exterior plus a tuple of holes sorted by canonical coordinates. Edge IDs follow zone ID, ring index (exterior 0) and directed edge index from zero, joined by underscores. Reference south is zone0_0_0.

## Trusted inputs

| Record | Required content |
|---|---|
| Frame | crs LOCAL, vertical_datum LOCAL, origin (0,0,0), local_to_world identity Mat4. Translation already includes origin. |
| Site, MassZone | Site has id, frame and polygon. The sole zone has id, identical polygon, base_z, roof_z and roof_type flat. Assembly accepts a convex footprint without holes with a valid inward offset retaining every side. Kernel extrusion separately supports holes. |
| Storey | id, zone_id, index from zero, base_z, top_z. Positive contiguous bands cover the zone. |
| BuildingSpec | building_id, revision positive integer, site, zones, storeys, wall_thickness_m and roof_thickness_m positive. Roof fits within top band. |
| Fact | id, target_id, metric (width, depth, height, storeys, windows, doors, volume), unit (m, count, m3 respectively by dimension), expected number, absolute tolerance ≥0, authority synthetic, severity error or warning. Reference targets the building. Counts are exact integers. |
| ExpectedOpening | id, storey_id, edge_id, kind window or door, u_m, z_m, width_m, height_m. See placement below. |
| FixtureFacts | building_id, spec_hash, facts and openings as ID-sorted tuples. All required checks in 04 are errors regardless of optional warnings. |
| Camera | id, eye, target, up as Vec3, projection orthographic, horizontal_span_m positive, resolution (width,height) positive integers. Reject coincident eye and target or parallel up. Project up onto the image plane and normalize. |
| CameraSet | building_id, spec_hash, cameras and settings_id referencing pinned settings in the host policy. |

WP01 owns the expected schedule separately from the authored program. The authored program declares its openings independently using the ID convention in 04. A missing measurement, invalid reference or check exception fails verification. Numeric comparisons include the tolerance boundary. An advisory test cannot override a host check.

## Geometry and SDK

```python
box(size: Vec3) -> Solid
extrude(profile: Polygon, height: float) -> Solid
transform(solid: Solid, matrix: Mat4) -> Solid
difference(a: Solid, b: Solid) -> Solid
union(solids: Sequence[Solid]) -> Solid
intersection(a: Solid, b: Solid) -> Solid
to_mesh(solid: Solid) -> MeshArrays

assemble(spec: BuildingSpec) -> Building
wall_slot(building: Building, storey_id: str, edge_id: str, *, u_m: float, z_m: float, width_m: float, height_m: float) -> Slot
add_opening(building: Building, slot: Slot, *, opening_id: str, kind: OpeningKind) -> str
finalize(building: Building) -> ModelBundle
build_building(spec: BuildingSpec) -> ModelBundle
```

WP02 owns immutable solids. A box spans zero to positive size. Extrusion runs from z=0 to positive height. Accept proper rigid transforms in v0.1. Reject invalid dimensions, empty union input and unsupported transforms with GeometryError. A successful empty solid has is_empty true and zero triangles. A kernel error raises GeometryError, never an empty result. MeshArrays contains only read-only vertices and faces.

WP04 owns the mutable assembly handle and assigns IDs once. Each edge and storey gets one wall between the outer edge and corresponding inward offset, sharing mitred corner planes. Wall tops stop at min(band top, roof underside). The roof covers the whole exterior. For each slot, u_m measures centre from directed edge start and z_m measures bottom above storey base. Slot contains id, storey_id, edge_id, u_m, z_m, width_m, height_m, depth_m equal to thickness and local_to_building. Matrix columns are tangent, inward, up and exterior sill centre. South on storey 1 at u=2 and z=0.9 maps the slot origin to (2,0,3.9).

Require positive dimensions, clear jambs at both wall faces, a clear head, positive window sill and zero door sill. Reject touching or overlapping slots, foreign handles and duplicate IDs. Extend the cutter through both faces and below a door by 0.00001 m per the wall trial. Clip subtraction to its wall. Return opening_id. Finalize once and seal the handle. The authored entry receives just the approved spec. Optional run_tests(bundle) returns advisory CheckResults.

## Bundle and sidecar

- SemanticNode has id, parent_id (null only at root), level, kind and mesh_ids. One rooted acyclic tree descends one level at a time through site → zone → storey → facade or roof system → wall, window, door or roof → solid or cutter. Roof system belongs to the top storey. Each facade carries edge_id and references a storey parent. Other nodes have null edge_id. Derive spatial order by sorting openings by u within each facade. Each wall and roof owns a solid child. Each opening owns a meshless cutter child. Only solid leaves own meshes.
- Opening has id equal to its semantic opening ID, wall_id, kind and slot. Recompute transforms and validate membership against the approved spec. Match each schedule entry to exactly one opening and measured void. Material has id and opaque linear RGB triple in [0,1].
- BuildingModel contains spec_hash, nodes, materials, openings and mesh descriptors. Each descriptor has id, node_id, material_id, vertex_count, face_count and hashes of the raw vertex and index data. Require reciprocal unique mesh ownership. ModelBundle pairs the model with immutable MeshArrays keyed by descriptor ID.
- Store model.json and uncompressed meshes.npz. Members are ID plus _vertices.npy or _faces.npy, C order little-endian float64[N,3] and int64[M,3] respectively. Hash contiguous payload bytes. Require finite vertices, zero-based indices in range and positive counts for published meshes. Reject pickle, object arrays, duplicate or unexpected members, mismatched headers, truncated data and excessive declared or actual sizes before array allocation. Fixture limits are 256 meshes, 64 MiB total archive and decoded arrays each, 4 MiB per JSON and 64 MiB GLB. WP05 must enforce these before decoding.
- AssetManifest contains building_id, spec_hash, frame, model_hash, glb_path, glb_hash, axis_transform, local bounds, compiler_version and node_mapping. Bake (x,z,−y) once, export one self-contained scene in metres with identity root. Each semantic ID maps to a tuple of (mesh_id, scene node index, primitive index within that node's mesh). Record empty tuples for meshless nodes and local slot bounds for openings. Include the semantic tree in the sidecar. Each primitive occurrence belongs to exactly one solid. Validate indices against the hashed GLB. Apply scene transforms and inverse axis mapping before comparing triangles, allowing vertex duplication at seams.

## Trusted ports and reports

```python
compile_building(request: CompileRequest) -> CompileReport
verify(bundle: ModelBundle, spec: BuildingSpec, facts: FixtureFacts) -> tuple[CheckResult, ...]
export_glb(verified: VerifiedBundle, spec: BuildingSpec, artifact_root: Path) -> AssetManifest
verify_run(run_root: Path, attempt_id: str) -> VerifyReport
render(artifact_root: Path, manifest: AssetManifest, cameras: CameraSet, verification: VerifyReport, output_dir: Path) -> RenderReport
```

Digest maps and version tables are sorted arrays of unique ID entries. A check records one scalar measurement, with null allowed for an unavailable measurement on failure. Successful build reports end at reload. Failure reports permit null digests where an input has not yet been read. See 09 for binding rules.

CompileRequest carries fixture_id, run_root and host-issued attempt_id. Resolve inputs through a reviewed registry outside the run binding ID to source, spec, facts, camera and policy digests. Accept no trust flag or arbitrary program path. Validate exact bytes before executing the captured source in a fresh trusted worker with controlled imports and no run directory on the import path. Treat worker output as data. Only WP05 constructs an in-memory VerifiedBundle after host validation, binding the immutable bundle to spec and facts hashes. Recheck that binding at export. verify_run independently reloads and measures saved outputs without importing source. WP07 passes the approved CameraSet and successful VerifyReport for the current attempt. Renderer receives a validated manifest and resolves paths against artifact_root, the build directory. The manifest references asset.glb relative to that directory. Allow only regular files under the designated root. Reject absolute artifact paths, traversal and symlink components.

CheckResult includes id, severity, passed boolean, measured and expected JSON values, message and node_ids. CompileReport, VerifyReport and RenderReport include attempt_id, stage (input, execute, geometry, verify, export, reload, render or publish), status (pass, fail or timeout), checks, input and output digest maps, tool versions, duration_ms and nullable error with code and message. Codes are invalid_input, trust, execution, geometry, check_failed, export, reload, renderer_missing, render, timeout, conflict or io. CompileReport adds source_hash, spec_hash and metrics. VerifyReport binds the build record hash and remeasured metrics. Report hashes exclude the report itself. RenderReport binds the verification, GLB, cameras and settings hashes and lists camera IDs, relative PNG paths, hashes and dimensions. Preserve the first failing stage even if no model exists. CLI exits 0 on success, 2 on bad input or conflict, 124 on timeout and 1 on other failures.

## Run protocol

One writer per run. Build creates a fresh attempt under attempts/<id>/ in a new or compatible run. Refuse conflicting fixture IDs, active writers or an unfinished attempt requiring explicit recovery. Use private staging and atomic same-filesystem renames. Each completed stage directory is immutable.

1. **Built** requires build/inputs/{spec.json,facts.json,cameras.json,building.py}, build/{model.json,meshes.npz,asset.glb,manifest.json,compile.json,record.json}. The host record binds fixture, attempt, policy, dependency versions and input/output hashes including the compile report. Build already checks geometry and GLB reload.
2. **Verified** requires verify/verify.json after independent saved-data checks. Reject changed inputs against the external registry. Verify and render select the current attempt via current.json, never a directory timestamp. Repeating a successful command revalidates its existing outputs without overwriting them.
3. **Rendered** requires render/render.json and render/<camera-id>.png for all four views. Revalidate the digest chain before rendering and publication. Atomically replace last_valid.json with attempt ID and record, verification and render hashes only after all checks pass. This pointer identifies a complete fixture run. Version release still requires 04's independent repeat and human review.

Keep failures in separate uniquely named diagnostic files. Never fall back silently to a prior attempt. An interrupted writer leaves the release pointer unchanged. After explicit inspection and cleanup of stale staging or locks, start a fresh attempt. No automatic resume, general cache, evidence, plan or agent state in v0.1.
