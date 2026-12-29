# Libraries, risks and decisions
Candidate libraries include NumPy (arrays), Shapely/GEOS (polygon validity, offsets, unions), Manifold3D (solid booleans), Trimesh (mesh validation and glTF export), Pydantic v2 (schemas), pytest and Hypothesis (property tests), uv (lockfile), pyproj/PROJ (CRS), OSMnx or pyosmium (OSM retrieval/parsing; choose one after spike), httpx (provider adapters), rasterio (orthophoto/DTM), laspy (LAS/LAZ; optional lazrs), Pillow/OpenCV (image crops/poses), Blender (headless renderer), Three.js GLTFLoader (viewer), Khronos glTF Validator (independent format validation). Evaluate mapbox-earcut for polygon triangulation if needed. OSM2World is a useful baseline, not an MVP dependency. Check licences, platform wheels, pinned versions and transitive dependencies before adoption. Do not install everything now.

| Risk | Mitigation / gate |
|---|---|
| Untrusted Python escapes AST filter | OS sandbox, no network/secrets, read-only mounts, resource limits, adversarial tests; block agent code until verified |
| Boolean failures on coplanar/sliver faces | Manifold spike with openings and holes, deterministic epsilon, fail rather than silently patch |
| Geometry metadata lies | Independent mesh-based oracle and negative fixtures; trusted fact file |
| GLB axis or precision errors | Explicit transform, local origin, reload tests and known camera landmarks |
| Imagery sparse/old or legally restricted | Provider coverage/licence spike; uncertainty and provenance; manual evidence fallback |
| OSM footprint errors and conflicting heights | Survey locks, explicit patch and human review; LiDAR date/vertical datum checks |
| CLI usage cap unavailable | Time/call limits, log observed usage, fail closed for strict monetary budget |
| Visual judge inconsistency | Frozen crops, independent judge, same views, regression checks, human review |
| Parallel merge drift | Joint trial, reviewed freeze, ownership by path and real handoff checks |
| UK terrain/bridges/roads | Explicit vertical datum and grade separation; defer to v0.8 |

## Decision register after review

The [review](06-design-review.md) records the initial environment. The [completed trial](08-trial-results.md) supersedes its provisional dependency assessment for this machine.
- ADR-01: static GLB + semantic sidecar, not URDF; approved by brief, mapping defined in 03 pending trial.
- ADR-02: no interior slabs except roof, empty apertures in reference; fixture accepted per 04.
- ADR-03: trusted fixture path in v0.1; hardened untrusted execution v0.2 before any agent code. Choose Linux container/VM isolation on macOS; validate actual resource and network controls.
- ADR-04: CPython 3.12.13 and uv 0.11.29 passed offline replay.
- ADR-05: immutable L0–L2; separate grounding amendment stage, stricter than paper.
- ADR-06: retain numeric tolerances and use 0.00001 m cutter extension per 08.
- ADR-07: CPU Blender renderer, orthographic reference cameras; pin Blender 5.3.1 build 6dba84d904e6 for local repeats.
- ADR-08: UK evidence providers, licences and vertical datum unresolved; not a v0.1 blocker.
- ADR-09: Codex CLI flags, authentication, image input and usage reporting must be verified against installed version before v0.3. No assumption of exact API or pricing.

## Validated wall environment

The [lock](../../uv.lock) uses PyPI wheels. CPython 3.12.13 imported NumPy 2.6.0, manifold3d 4.0.0, Shapely 2.2.0 with GEOS 3.14.1, Trimesh 5.2.6, SciPy 1.18.1, Pydantic 2.14.4 and Pillow 13.0.0. SciPy is required for Trimesh body_count. No spatial index, network graph or triangulation extras were needed for this fixture. Node 26.5.0 ran gltf-validator 2.0.0-dev.3.10 from the npm registry. Blender ran as a separate process. Keep these locks for the local trial.

Use these packages for local validation. Installed metadata identifies Apache licensing for Manifold and Apache-2.0 for the validator, MIT for Trimesh and Pydantic, MIT-CMU for Pillow and BSD-family licensing for Shapely, NumPy and SciPy with additional bundled notices. Preserve upstream notices. Keep Blender separately provisioned. Review bundled native library terms before distributing binaries. Other platforms remain untested.
