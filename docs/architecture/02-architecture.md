# CityForge architecture — approved direction

## Scope and boundaries
Factory, not a bespoke scene. A building is a versioned specification plus a program, compiled into static semantic meshes and GLB. Python owns all stage transitions. Blender only imports GLB and renders; no modelling in Blender. Three.js consumes assets later. v0.1 is offline, synthetic and deterministic; no model call required. A minimal manual compile/render path is included to satisfy the first milestone; v0.2 hardens and automates it.

## Full pipeline after v0.1
Coordinate → evidence bundle → deterministic draft → proposed revision → trusted approval → frozen spec/facts → plan → building program → isolated execution → independent verification → GLB → matched renders → optional refinement → publish → city assembly. Each arrow consumes versioned artifacts, never mutable shared agent state. Failure terminates or retries within policy; publish only a verified snapshot. Grounding can return to evidence retrieval with a bounded budget; massing defects go back to grounding, not facade decoration.

## Planned repository
```
pyproject.toml
uv.lock
AGENTS.md
src/cityforge/
  contracts/       # WP1; Pydantic, JSON schema
  geometry/        # WP2; solid operations
  evidence/        # WP3; adapters, grounding
  sdk/             # WP4; public API, assembly, slots
  compiler/        # WP5; policy, worker, verification, export
  renderer/        # WP6; Blender subprocess and script
  runtime/         # WP7; adapter, orchestration, budgets
  city/            # later terrain/roads/assembly
  skills/          # later approved reusable functions
  cli.py           # integration owner WP7
viewer/            # WP8; TypeScript/Three.js
prompts/           # versioned stage templates
fixtures/reference_building/ # trusted spec, facts, cameras, authored example
schemas/           # generated, checked in
tests/            # unit, contract, integration, adversarial, golden
docs/architecture/
docs/work-packages/
runs/             # ignored; immutable outputs by run ID
```
Keep dependency imports directed: contracts has no domain imports; geometry depends only on contracts if needed; SDK depends on geometry/contracts; compiler on SDK/geometry/contracts; renderer on contracts and exported assets only; runtime coordinates via ports; viewer consumes GLB/manifest, never Python.

## Coordinates and geometry
UK input EPSG:27700 metres; transform WGS84 using pyproj always_xy, record transformation accuracy. Vertical datum separate (ODN where known); unknown never silently zero for real sites. Local origin near footprint, axes X east, Y north, Z up, right handed; synthetic origin (0,0,0), CRS LOCAL. GLB uses (x,z,-y), right handed Y-up; apply once at export, record matrix. Blender importer handles glTF axes; camera transforms tested against landmarks. Keep world coordinates float64 and local mesh coordinates small. Polygon rings CCW exterior/CW holes; stable side IDs follow canonical ring ordering. Reject invalid geometry rather than silently repair surveyed boundaries. Use Manifold for closed solid booleans, Shapely for 2D, Trimesh for mesh representation/export. Explicit tolerances and no random geometry.

## SDK
L0 site footprint/frame; L1 mass zones with elevations; L2 storey bands; L3 facade layout and bay rhythm; L4 semantic elements (wall, window opening, door opening, roof, trim); L5 shape factories. Assembly creates perimeter wall solids and flat roof from frozen spec; no internal slabs in MVP. Facade slots use edge-local tangent, inward normal and vertical axis, measured along true edge. In v0.1 the SDK creates L5 solids and cutters internally. Later L4 places public L5 factories; wall openings are explicit subtraction operations with through-wall cutters. Semantic opening nodes may be meshless; optional frames/glazing separate from structural wall, but reference fixture leaves openings empty. No direct mesh mutation by agent. Later complex shapes add primitives without changing hierarchy.

## Trusted v0.1 path

Use [03](03-contracts.md) for authoritative signatures and artifact states. Resolve a reviewed fixture ID, capture approved bytes, build once, remeasure the saved bundle and render the verified GLB. No evidence, plan, cache, agent, generic stage runner or resume machinery is needed. Only the host may advance the complete-run pointer. See [04](04-v0.1-plan.md) for release checks.

## Compiler hardening from v0.2
Trusted host validates input schema and hashes, checks source AST for allowed imports/constructs, executes in separate OS-isolated worker with read-only SDK/spec/facts and no network/secrets, bounded CPU/RAM/time/output. AST is not a security boundary. Worker emits data only (no pickle); host revalidates arrays, topology and semantic relationships. Reject NaN, invalid indices, degenerate triangles, non-watertight structural solids, inconsistent winding, negative volume, invalid IDs, out-of-envelope mass and disconnected elements (contact tolerance; openings exempt). Verify geometry-derived facts independently of agent tests. Export GLB only after checks; reload and compare geometry/semantic mapping. Cache by source, inputs, policy, dependency and tool versions. Do not execute untrusted programs until OS isolation is verified; the approved trusted fixture can run locally first.

## Evidence and grounding (v0.3+)
Provider adapters return immutable content-addressed evidence, capture date, licence, source URI, pose and uncertainty. OSM polygons/tags/parts, Mapillary imagery, licensed orthophotos, EA LiDAR DSM/DTM and planning/listed-building sources. Keep original data and derived crops separately. Sector selection and pose estimation deterministic where possible. LiDAR estimates height using robust DSM minus DTM samples and masks; record date/resolution/uncertainty. Agent proposes typed patch with cited evidence; deterministic gate checks surveyed zones, overlap, gaps, elevations, consistency and conflicts. Lock individual surveyed fields. Require a reason for unknowns. Return a proposed spec with parent hash, evidence and validation report for explicit approval. A stale parent invalidates the patch. Record image intrinsics, crop transforms and coordinate frame. Human approval for disputed surveyed facts. Never treat absence of evidence as absence of feature. Do not redistribute imagery without rights.

## Runtime and refinement (v0.3+)
Approve a hashed plan before granting candidate write access. Each stage gets a fresh workspace view and explicit allowed outputs. Trusted orchestrator stages evidence, spec, facts, plan, source, compile report, renders and manifest. Codex headless adapter launches a pinned CLI version using verified flags, JSON events if available, timeout and process-group kill; no shell interpolation. Separate agent sandbox from compiler sandbox. Read-only SDK, verifier, prompts and acceptance facts; no credentials except scoped runtime auth. Stage output schema and hashes checked before transition. Default proposed limits: 2 retries per stage, 10 min per task, 3 refinement rounds; token/cost caps where observable, otherwise hard call/time caps and explicit unknown spend. Persist stdout/stderr with secret redaction, usage, exit codes, artifact hashes and tool versions. Atomic last-valid pointer; interrupted runs resume only from verified checkpoints. Independent critic freezes defect IDs, target crop and criteria; coder edits candidate only; fresh judge sees baseline/candidate same cameras, no coder rationale. Bind every verdict to defect ID, frozen baseline, latest accepted attempt and candidate. Reject missing, duplicate, indeterminate or regressed comparisons. Accept only if deterministic checks pass, no frozen defect regresses and at least one improves; otherwise rollback. L0–L2 repair requires grounding restart.

## Skills and city assembly
Later compare strong/base on same evidence; inventory all top-level candidate functions including repairs and unused helpers before filtering, record every disposition and extract reusable L4/L5 functions. Parameterise dimensions in local slots; no building-specific coordinates or fallback dimensions in signatures or bodies. Gate on synthetic host with varied parameters, static form, replay on original and held-out cases; human review promotes immutable version. SDK/verifier updates only through normal reviewed engineering. City assembler places local GLBs by manifest origin, tiles around floating origin, builds terrain from DTM, roads by tag width > lanes > class, unions junctions and handles grade separation explicitly. Furniture instanced from category generators. UK road rules and accessible walkability require separate acceptance tests. No invented mapped objects.

Before scheduling skill or city work assign owners. Include party-wall, boundary alignment and adjacent-tile checks. Future provider, stage, defect, verdict and viewer contracts need separate review when representative data exists.
