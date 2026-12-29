# WP01 contract freeze · v0.1 · schema 1.0

The synthetic building interfaces are ready for downstream development. Use the Git commit introducing this document as the common worktree base. This is the engineering review of the WP01 and integration requirements by the same engineer. No separate external review is implied.

The [wall trial](08-trial-results.md) established numerical feasibility. The [reference fixture](../../fixtures/reference_building/) supplies the three trusted input documents. The [stage examples](../../fixtures/contracts/) use placeholder hashes for absent artifacts and synthetic measurements. Never register them as approved runs. The fixture's canonical spec SHA-256 is `fd47f5dccd5e10737ae35d17cfe60f8495611316a0870b986b1d83a090e479dc`.

## Implementation decisions

- [Document](../../src/cityforge/contracts/base.py) provides read(path), parse(bytes), canonical() and digest(). Read only after the host checks the path. Use these entry points for external documents so size and duplicate-key checks run before Pydantic parsing. JSON Schema checks shape and local constraints. Run Python validators for canonical ordering, geometry, references and cross-document invariants.
- [Inputs](../../src/cityforge/contracts/inputs.py) normalize ring starts and ID collections. Preserve band order. Call facts.bind(spec) and cameras.bind(spec, approved_settings_id) before use. The reference settings ID is cycles_cpu_v1. Resolve the actual approved settings in host policy. Camera.image_up() returns the projected normalized vector.
- [Assets](../../src/cityforge/contracts/assets.py) use a tuple of (mesh ID, MeshArrays) pairs in memory. Read-only buffers own copies. Descriptor hashes cover C-order payload bytes. Call model.bind(spec, facts) and manifest.bind(spec, model, glb_bytes). Semantic node_mapping uses one entry per node, including meshless nodes. WP05 still checks actual GLB indices, matrix application, triangles, archive headers and independent geometry.
- [Reports](../../src/cityforge/contracts/reports.py) represent keyed tables as sorted ID entries. Attempt is the current pointer. Release is the last valid pointer. Use canonical digests for document links and raw SHA-256 for source, buffers, PNGs and GLB. RenderReport.bind checks the successful verification, manifest, approved cameras and settings digest. Release.bind checks the attempt and report chain. Neither replaces the host's trusted registry, file rehashing or required-check policy.
- [Schemas](../../schemas/) cover 11 JSON roots. CompileRequest, ModelBundle and the host-only verified capability stay in memory. The trial's minimal manifest remains a separate historical format. Its two real NPZ payloads and GLB digests were exercised against WP01 expectations. Tests reuse the wall payload for descriptor checks only. A full building has yet to be authored and measured.

## Verification

Using Python 3.12.13 and the locked dependencies in a fresh offline virtual environment, 41 tests passed. Ruff lint and format checks passed. Coverage includes stable hashes across cyclic ring starts, signed zero and order changes, rejection of malformed geometry and references, corrupted arrays and mappings, failed stage examples, stale release links and Draft 2020-12 validation of all schema snapshots. Independent validation caught nonstandard numeric keywords during development. A regression test now checks negative dimensions and sills in the external schema.

From the repository root after provisioning the cache, run

```sh
env UV_CACHE_DIR=.uv-cache UV_PYTHON_INSTALL_DIR=.uv-python uv sync --offline --locked
.venv/bin/python -m pytest -q tests/contracts
.venv/bin/ruff check src tests
.venv/bin/ruff format --check src tests
```

For an approved contract revision regenerate snapshots using `.venv/bin/python -m cityforge.contracts`, review the schema and fixture diffs, then rerun downstream examples. Keep current snapshots unchanged when checking for drift. The project now installs the src package via uv_build. The original wall run's lock digest remains associated with its historical commit.

## Next handoffs

Follow [04](04-v0.1-plan.md). WP02 supplies the solid kernel. WP04 can prepare placement checks. WP05 can build independent oracles. WP06 and WP07 can use the sample artifacts and reports. Integration still owns the authored building, registry, shared CI and release checks. No downstream package is accepted solely from these examples.
