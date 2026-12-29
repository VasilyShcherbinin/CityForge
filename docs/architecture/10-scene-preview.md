# CityForge v0.2 preview

[Offline gallery](../../demo/gallery/index.html) · [Guildhall](../../demo/gallery/guildhall.png) · [LiDAR view](../../demo/gallery/lidar.png)

## Reproduce

Use the [root setup](../../README.md) and a fresh output path for each run. All three use the same compiler, GLB checks, reinspection command and interactive renderer. The gallery builder reinspects every asset.

```sh
for id in guildhall reference_building st_marys
do
  .venv/bin/cityforge compile --fixture "$id" --out "runs/studies/$id" || exit 1
  .venv/bin/cityforge inspect --run "runs/studies/$id" || exit 1
done
node demo/gallery/bundle.mjs runs/studies
.venv/bin/pytest -q
```

| Trusted example | Height | Groups | Triangles | Additional checks |
|---|---:|---:|---:|---|
| Reference shell | 9 m | 13 | 332 | Frozen spec, schedule, geometry oracle, semantic manifest and byte match to v0.1 |
| St Mary’s | 61 m | 8 | 174,170 | Tower side, spire height and byte match to original study |
| Synthetic guildhall | 9 m | 7 | 27,030 | Six closed volumes and a separate detail group |

All three passed Khronos validation with zero errors and warnings. The full local suite passed 97 tests. Desktop Chromium exercised model switching, plan, south, detail visibility and the height grid. A phone-sized viewport exercised St Mary’s.

## Scope

The [scene compiler](../../src/cityforge/scene/__init__.py) assembles named meshes in local metres, maps Z up to GLB Y up, exports, validates and reloads before renaming a private directory under a single-writer lock. Each output contains scene/asset.glb and scene/scene.json with profile, SHA-256, bounds in GLB axes, triangle counts and validation totals. Reinspection compares group membership, identity transforms, finite nondegenerate triangles, float32 positions, indices, authored vertex colours and report bytes. It reads saved worker arrays for the reference and regenerates expected geometry from trusted package code for the other two. Use trusted local runs only. The report detects drift but carries no signature.

The [massing API](../../src/cityforge/massing/__init__.py) accepts connected plans including concave polygons and holes. Gables clip a triangular prism to each profile. Raised zones require full support on flat roofs. Conservative prism overlap checks exclude intersecting roofs. Roof valleys, wall openings and interiors remain outside this API. The [detail library](../../src/cityforge/scene/details.py) places arches, lancets, tracery, stepped piers and portals on oriented planes. The tower is a movable, uniformly scalable prototype. The guildhall demonstrates reuse. The church retains its bespoke overlapping masses and thin facing surfaces.

The frozen build, verify and Blender render workflow remains available for the reference release. The preview uses Three.js and has no release pointer. Only the shell carries the full structural contract. Applying its solid-volume guarantees to decorative surfaces would be misleading.

## Next decisions

1. Verify the disputed spire against higher-resolution returns or a surveyed elevation. See the [evidence study](11-southampton-evidence.md). The height layer visualises the complete grid, including trees, in its own frame. It is independent of model generation.
2. Establish a Linux test environment and complete the [isolation checks](12-isolation.md) before accepting generated programs. The runner remains disabled.
3. Test a further real building from reviewed inputs and define independent checks for roof pitch, façade alignment and opening placement before automating reconstruction.
