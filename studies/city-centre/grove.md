# Phase 3 | Above Bar, Guildhall Square and the western edge of East Park

[Open the Three.js street viewer](../../runs/three/index.html) · [Rebuild and render the twelve views](../../docs/THREE.md#above-bar-street)

The browser build uses the same staged geometry and cameras. The measurements and replay instructions below describe the earlier Unreal version.

[Interactive comparison](../../runs/grove/index.html) | [All twelve views](../../runs/grove/before-after.jpg) | [Above Bar](../../runs/grove/canopy.jpg) | [Guildhall Square](../../runs/grove/guildhall.jpg) | [East Park](../../runs/grove/east-park.jpg) | [Verification](../../runs/grove/SurveyGrove04/verified.json)

SurveyGrove04 is a separate UE level based on [SurveyPortrait02](portrait.md). The links to local outputs work after the study runs. The release, building grades, browser model and earlier maps remain unchanged.

## Photographic basis

- [Guildhall Square evidence](grove-square.md) compares views looking east and west with the council's planting plan. The two diverging rows of six follow the design count. Their exact locations, pruning and tree grilles are interpretations.
- [Southampton's Above Bar character study](https://www.southampton.gov.uk/media/h4nhwdi4/ca09_above_bar_af.pdf#page=2) describes the contrast between prominent plane trees by Palmerston Park and smaller street planting. [Bark Platanus](grove-textures.md) supplies the trunk colour, normal and roughness. This is a shared material across six forms. Its use does not confirm the species at individual locations.
- [David Martin's path through East Park](https://www.geograph.org.uk/photo/7570652), 6 August 2023, Geograph CC BY-SA 2.0, shows mature spreading crowns, open mown ground and occasional leaves. The summer view informs canopy shape and path clearance. The study retains the existing autumn light and colour. The reference JPEG has SHA-256 `5ffa9b8f9262ea524bd2a6163ccef52bdeefce218648b73479e912c812444254`. Reference photos stay outside the game and repository.

## Construction and review

Within the local ENU bounds of -1105 to -890 m east and 1090 to 1560 m north, the script moves 179 existing tree placements to new instanced meshes. It reuses each original world transform for both bark and canopy. Four compact forms serve the streets and two wider forms serve 28 trees around the park edge. Adding twelve square trees brings the total map population from 10,064 to 10,076. The grass treatment is a local trial near B11.

Branch rings follow a transported frame. The bark UVs follow arc length and use mean circumference per branch, so roots and scaled instances stretch the scan. Leaves attach to terminal shoots and fold around a central vein. Vertex colours carry pigmentation, exposure and variation into a two-sided foliage material. Branches and leaves are static. The short ground cover uses a shared upward lighting normal to approximate a continuous surface.

The ground layer adds 12 radial grilles, 4,006 fallen leaves around trees and kerbs, and 384 grass blades at the grilles. The park patch adds 96,000 blades and 243 fallen leaves. Samples use the grass triangles and exclude path and road edges. The driving grid changes 38 previously empty half-metre cells at the new trunks. All height samples, roads and parking cells remain intact.

## Visual comparison

| Views | Observation |
| --- | --- |
| B01, B05, B07, B09, B12 | The close Above Bar views show bark, split trunks and small drifts of leaves at the kerb. B07 remains a shop view. The tree row is still quite regular, and the static people and bicycles are unchanged. |
| B02, B04, B08, B10 | The tree still partly obscures Park House from the front. The lamp by Cafe Parfait is also unchanged. These were retained as controls for the architecture. |
| B03, B06 | The rows frame the portico and keep the west court open. The real wet-weather view has stone seating, tall light masts and different paving. The simulated scene retains dry paving, earlier timber planters and simpler lamps. |
| B11 | The first trial gave the park the same upright forms as the street. Wider forms and curved limbs improve the canopy along Park Walk. The summer reference has larger, closer crowns over the path. The scale of the open lawn, the density of the far trees and the path furniture still need checking in more views. |

The 3200 x 2400 stills use the Phase 2 cameras plus two new eyes at 1.65 m above the ground. B11 is approximately 10 m east of Park Walk and 77 m north of New Road in the original mapped frame. The East Park photograph is a landscape reference from a different viewpoint. No pixel-level match is implied.

## Render checks and cost

The level was saved and reopened in a fresh Unreal 5.9 process. The audit checks all 139 existing static mesh entries, three additions, instance inventories, tree positions and scales, weather, ground data, captures and source hashes. All 22 delivery files (88.75 MiB) passed verification in SouthamptonMap. The drive plugin passed its 16 checks. In the park close-up a backface sign incorrectly inverted the world-space lighting normal in trial 03. Trial 04 removes the inversion, which reduced the dark stippling at the base of the grass.

The RTX 4090 and i7-14700K ran 180 frames per camera at 1270 x 830, 100% screen percentage, with a small yaw sweep and 72 fps cap. Still renders are separate. The first final-level profile overlapped an active editor viewport. It is retained locally as contended.json and excluded below. The repeat started after GPU utilisation fell to 2%. These samples describe the editor test at the stated resolution. Frame times in a full drive will vary.

| Camera | Previous GPU ms | New GPU ms | New frame median ms | New frame p95 ms |
| --- | ---: | ---: | ---: | ---: |
| B01 | 10.09 | 10.60 | 13.89 | 13.89 |
| B02 | 7.97 | 8.53 | 13.89 | 13.89 |
| B03 | 10.27 | 9.28 | 13.89 | 13.89 |
| B04 | 5.41 | 6.35 | 13.89 | 13.89 |
| B05 | 7.84 | 10.68 | 13.89 | 13.89 |
| B11 | 5.89 | 6.83 | 13.89 | 13.89 |
| B12 | 7.16 | 10.17 | 13.89 | 13.90 |

The mean of the seven camera GPU medians rose from 7.80 to 8.92 ms. Peak local graphics memory went from 4,319 to 4,502 MB. The full tree geometry is expensive along the avenue. Profile distance-based simplification before extending this treatment citywide.

## Replay

Use the prepared Windows workspace with [Phase 2](portrait.md#replay), SurveyPortrait02, the original Data FBX files, Saved/StreetInputs/markings.npz, Saved/Benchmark/SM_CF_Benchmark_roadpaint.fbx, and the earlier runs/areas kerbs.npz, leaves.npz, kerbs.json and pits.json. The first build needs the [CC0 scan downloads](grove-textures.md). Chrome and the local Playwright install under runs/v2 generate the comparison sheet. Use a fresh suffix when rebuilding.

~~~powershell
$level = 'SurveyGrove05'
$runner = 'scripts/unreal/run_grove.ps1'
powershell -NoProfile -ExecutionPolicy Bypass -File $runner -Level $level -Baseline -Profile
powershell -NoProfile -ExecutionPolicy Bypass -File $runner -Level $level -Profile
.venv/Scripts/python.exe scripts/audit/grove_review.py $level
node scripts/audit/test_benchmark.mjs --grove
.venv/Scripts/python.exe -m pytest tests/ocean -q
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level $level -CheckDrive -UpdateShortcut
~~~

Use -Recapture for new stills of a saved level and -ProfileOnly for timings. Add -Baseline to -ProfileOnly to time the parent. The staging manifest must correspond to the target revision. The installer checks parent content, the drive plugin, and all 22 local study files. It runs 16 driving checks before switching Drive Southampton and backs up the prior shortcut under runs/grove in the new level's folder.
