# CityForge Unreal workflow

Use paths relative to the repository root. Choose the smallest existing study that demonstrates the change. Old study runners contain fixed parents, actor names, camera IDs, file counts and sometimes hardcoded masks. Running an old script with a new label can silently omit later districts.

## Discover the actual baseline

Check `git status --short --branch` and the latest relevant commits. On the prepared PC, these commands read installed shortcuts and local verification records without launching Unreal.

```powershell
$desktop = [Environment]::GetFolderPath('Desktop')
$shell = New-Object -ComObject WScript.Shell
foreach ($name in 'Drive Southampton.lnk','Southampton Building Quality.lnk') {
    $path = Join-Path $desktop $name
    if (Test-Path -LiteralPath $path) {
        $shell.CreateShortcut($path) | Select-Object TargetPath,Arguments
    }
}
Get-ChildItem runs/*/*/verified.json -File | Sort-Object LastWriteTime -Descending |
    Select-Object -First 12 FullName,LastWriteTime
```

Reconcile shortcuts with the requested level, installed project content and study records. Resolve the actual project and editor paths. Inspect the relevant `verified.json`, `surfaces.json`, poses, manifests and source hashes. Locate the current mesh supplying each surface. A level can inherit much of its content from earlier studies. Check `docs/UNREAL_REPLAY.md` and `studies/ocean-village/README.md` if the checkout lacks prepared inputs. A fresh checkout may have no release assets, quality data or installed project. Identify missing prerequisites and continue with the source or evidence tasks that are possible.

Use `.venv/Scripts/python.exe` for the project scripts and surveys, `runs/street-venv/Scripts/python.exe` for the Blender Python exporters and Unreal's embedded interpreter for editor scripts. The verified workflow uses a separate `unreal/CityForge` authoring project with offscreen editor processes. It works without a live MCP connection. Leave unsaved editor sessions intact.

## Pick a precedent

| Need | Inspect selectively |
|---|---|
| Whole district | `studies/city-centre/README.md`, `scripts/unreal/centre_views.py`, `centre_sections.py`, `centre_cut.py`, `centre_export.py`, `scripts/audit/centre_review.py` |
| One landmark or multiple overlapping IDs | `studies/city-centre/tower.md`, `scripts/unreal/civic_tower.py`, `tower_export.py`, `run_tower.ps1`, `scripts/audit/tower_review.py` |
| Bridges, shopping precincts, covered roads | `studies/city-centre/precinct.md`, `scripts/unreal/precinct_ground.py`, `precinct_export.py`, `scripts/audit/precinct_review.py` |
| Brick, glazing, interior depth, shops | `docs/OCEAN_FINISH.md`, `studies/city-centre/benchmark.md`, `portrait.md` and their referenced shaders and geometry |
| Public space, planting, weather and water | `docs/OCEAN_STREETS.md`, `docs/OCEAN_TIDE.md`, `docs/SOUTHAMPTON_AREAS.md`, `studies/city-centre/grove.md` |
| Residential and heritage fronts | `docs/OCEAN_VILLAGE.md`, `docs/OCEAN_PHOTO.md`, `docs/OCEAN_FRONTS.md` and the corresponding `scripts/unreal/photo_*.py` |

## Build a district pass

1. Record evidence, decisions and replay instructions in `studies/<slug>/`. Keep local outputs in `runs/<slug>/<revision>/`, mesh staging in `unreal/CityForge/Saved/<study>/` and new UE assets under `/Game/CityForge/<revision>/`. Use unique revisions. Keep the active map available for rollback. Isolate changes to generated geometry in reproducible overlays or keyed replacements.
2. Define baseline poses in local east, north and absolute ODN metres. Use public approaches at about 1.65 m above the local surface, close-ups, opposing angles and an aerial. Check obstruction by trees, walls, bridges and interiors. Retake poor views on both levels. Use identical exposure, field of view, aspect ratio, rendering settings and warm-up for each pair. The project origin is OSGB (442960, 110840). Unreal world coordinates in cm are (100E, -100N, 100Z) relative to that horizontal origin. The existing camera helper handles metre conversion. Avoid double conversion.
3. Model to surveyed outlines and real dimensions. Use ground, setbacks, stepped podiums, entrances, window rhythms, roof ridges and signage as anchors. Test setbacks with photographs from opposing directions. Preserve varying ground heights. Inspect the LiDAR surface directly when the ground slopes, footprints overlap or one tower spans multiple IDs. Check neighbouring features before applying an apparent offset. Keep the original source ID and foundation history.
4. Match superseded faces against the current mesh by verified ranges or exact ordered vertices, including earlier overlays. Bounding boxes alone can remove neighbouring geometry. Reuse `exclude_union.py` and `portrait_export.py` where appropriate. Verify retained coordinates, winding, vertex colours, normals, material roles, UVs and extra glazing channels. Check new triangles for invalid or degenerate geometry. Record removed, retained and added counts plus hashes.
5. Respect the single-height driving grid in `scripts/unreal/drive_ground.py`. Test occupied cells against roads, parking, bridge clearances and paths. Keep terrain bytes stable for a placement-only edit. Sample both travel lanes and their approaches, and inspect geometric cross-sections below structures. A road cell alone cannot prove the opening is clear.
6. Extend or adapt the runner, study routing in `compare_building.py`, parent and output paths, inventory checks and reviewer together. Explicitly register the new study for captures and any profiling. The existing `precinct_level.py` has separate parents for tower and precinct only. Save into a fresh map, reopen in a new UE process and verify the loaded world name. Inspect logs for Python errors, shader failures, import warnings and missing assets even on exit code zero.

## Test and hand over

- Compare all changed views and a few unaffected controls visually. Inspect street and aerial images at full size for visible seams, wrong scale, missing faces, duplicated signage, light leaks, floating props and foliage blocking references. Correct defects at the source. Rerender until the intended change and regression checks hold, or document the concrete remaining limit.
- Use `scripts/audit/roof_compare.py` for per-ID v2 versus revised geometry. Reconstruct the full current roof including inherited faces when assessing later levels. Check coverage, median absolute error and hits differing by over 3 m on the same valid cells. The Centre screen uses at least eight hits, coverage of 90% or more, median at most 2 m and at most 25% over 3 m. Report absolute ODN and local relative results separately. Treat LiDAR fitting as an internal check.
- Verify the reopened inventory, unrelated actors, trees, sky, instance transforms and drive grid against the declared changes. Run the relevant Python tests and browser comparison checks. If profiling, adapt `finish_profile.py` to the new poses. Match settings, hardware, viewport, FPS cap and sample length. Report GPU median, p95 and memory at street and aerial views. Capped results cannot predict uncapped FPS.
- Publish paired screenshots and the versioned quality overlay. Run the scope verification in [selection and evidence](evidence.md). Preserve the parent audit and local manual reviews. For deployment, extend `scripts/unreal/install_finish.ps1` and, if relevant, `photo_shortcut.ps1` with explicit validated study branches. Maintain the parent hashes, expected inventory, camera counts and path checks. Verify the target project and standalone driving route before activating a shortcut. The standard route does not cover every new street. Verify the changed route separately and accurately describe what ran. Keep backups and previous levels. Do not publish a release as part of a district improvement.
