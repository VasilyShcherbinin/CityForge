# Wall trial results · 29 December 2026

**Pass for the wall experiment. Adopt the tested geometry and rendering settings.** Both clean offline runs met the [trial plan](07-validation-plan.md) without relaxing a threshold. The trial establishes a viable local toolchain. The full v0.1 interface freeze still requires WP01's production schemas, examples and shared contract review before opening parallel worktrees. No trial artifact is eligible for publication.

![South wall with a window on the left and a centred threshold door](../../trial/evidence/first/south.png)

## Measurements

| Gate | Expected | Observed in both runs |
|---|---|---|
| WP01 and integration | Locked offline imports, matching inputs, minimal schema round-trip | Pass. Reinstalled Python and npm dependencies offline. Identical input digests, trial manifest, GLB, settings and measurements. |
| WP02 and WP04 | 8.01 m³, connected watertight wall, 3 sections and clear threshold at 0° and 30° | Pass for all four margins. Worst absolute volume error 7.11 × 10⁻¹⁵ m³. Worst section boundary error 2.45 × 10⁻¹⁵ m after rounding section endpoints to 10 decimal places. |
| Contact and penetration | 1 mm contact, overlap ≤10⁻⁶ m³ | 0.9 mm accepted and 1.1 mm rejected for contact. Overlaps 0 and 5 × 10⁻⁷ m³ accepted, 2 × 10⁻⁶ rejected. Shared 12 × 8 m interface at 8.8 m returned successful empty intersection. |
| WP05 | Reload error ≤1 mm and volume within 0.001 m³ | Pass. 24 vertices, 48 triangles. Worst corresponding vertex displacement 1.35 × 10⁻⁷ m, including split seams. Reload volume 8.010000172 m³. |
| Validator | Zero errors, review warnings | Zero errors and warnings. Two hints for omitted bufferView targets on position and index data. Both consumers read the data correctly. |
| WP06 and WP07 | Visible asymmetric openings within 2 px and mean RGB difference ≤1/255 | Pass. Worst error 0.92 px. Mean absolute difference 0 across decoded 1024 × 768 RGB images. GLB hash checked before import. |

Window boundaries in pixels were [277,337,354,414] in left, right, top, bottom order. Door boundaries were [482,542,354,461]. The open threshold uses the adjacent wall base for its bottom coordinate. Both aperture centres were clear and both flanks opaque. See [settings](../../trial/evidence/first/settings.json) for the exact camera, material, world, lighting and colour configuration.

**Adopt 0.00001 m of cutter extension** through each wall face and below a threshold. Zero, 0.00001, 0.0001 and 0.001 m passed. The smallest positive tested margin clears the measured numerical noise while minimizing overcut. Use Manifold's float64 output for structural checks, then check GLB separately. Retain the original volume, overlap, contact and image limits. These observations apply to this local wall scale and tested orientations.

## Negative controls and limits

The filled window failed independent section measurement at s0_window_2 before export. Bad counts, a declared 10 billion row array, a truncated GLB, an invalid primitive and a missing renderer all exited 1. A forced Blender timeout exited 124. [First process results](../../trial/evidence/first-failures.json) and [second process results](../../trial/evidence/second-failures.json) record actual exits. The main reports also include in-process rejections for stale GLB digest, mirroring and moving an interior vertex without changing bounds. The mapping for those in-process errors is recorded separately from process exits.

The archive reader checks declared shape and sizes before loading arrays. Each valid NPZ was 2,260 bytes, GLB 1,504 bytes and PNG 294,445 bytes. Keep the 64 MiB binary caps as ceilings. Full-scale mesh-count and JSON limits still need production boundary tests. The trial checks corresponding triangles in exporter order. A future exporter that reorders or retessellates faces will require a different comparison. The trial manifest is deliberately minimal. No production CLI, multi-wall topology, release pointer or isolation claim follows from this experiment.

## Reproduction and provenance

Base commit 4866d745f68a7e395a4d4dfe36c90cc497a49212. The initial body-count probe exposed a missing SciPy dependency. The recorded runs use the amended Python lock at commit 78eaa21 and [npm lock](../../trial/package-lock.json). Both reports contain exact input hashes and artifact sizes. On macOS 26.6.2 arm64, elapsed times inside the trial were 1.005 and 0.995 s excluding Python imports. Peak host RSS was 120,258,560 and 115,621,888 bytes respectively. Largest child RSS was 312,328,192 and 311,246,848 bytes. These are separate process maxima.

- [First run](../../trial/evidence/first/report.json) · [GLB](../../trial/evidence/first/wall.glb) · [validator](../../trial/evidence/first/validator.json) · [trial schema](../../trial/evidence/first/schema.json)
- [Second run](../../trial/evidence/second/report.json) · [GLB](../../trial/evidence/second/wall.glb) · [validator](../../trial/evidence/second/validator.json) · [image](../../trial/evidence/second/south.png)
- [Comparison](../../trial/evidence/comparison.json) · [runner](../../trial/repeat.py) · [measurement code](../../trial/wall.py) · [Blender script](../../trial/render.py)

From the repository root with the local caches provisioned, Blender and Node on PATH, and a fresh output path, run

```sh
env UV_CACHE_DIR=.uv-cache UV_PYTHON_INSTALL_DIR=.uv-python uv sync --offline --locked
npm ci --prefix trial --cache .npm-cache --offline --ignore-scripts --no-audit --no-fund
.venv/bin/python trial/repeat.py runs/replay
.venv/bin/python trial/failures.py runs/replay/first
.venv/bin/python trial/failures.py runs/replay/second
```

The missing.glb and oversized.npz artifacts are intentionally invalid negative controls. Use wall.glb for inspection. Blender emitted an architecture cache-line startup warning on this machine and completed both renders successfully.
