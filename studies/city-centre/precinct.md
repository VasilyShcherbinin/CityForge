# Westquay and City Centre landmarks

30 December 2026 | SurveyGrove04 to SurveyPrecinct03 | Unreal Engine 5.9.0

[Photographs and renders](../../runs/precinct/photos.html) | [24 camera comparisons](../../runs/precinct/index.html) | [246 district records](../../runs/precinct/buildings.csv) | [City audit](../../runs/quality/SurveyPrecinct03/index.html) | [Verified assets](../../runs/precinct/SurveyPrecinct03/verified.json)

## Which views changed

- [Westquay North](precinct-north.md). The Above Bar entrance has a recessed vestibule, three fabric spans, cables, shop fronts and an advertising seat. B01 shows the sign moved out from behind the entrance canopy. The bank is partly obscured. The shop signs are large and the pedestrian space much quieter than in the photo. B02 shows the John Lewis glazing and B04 the Arundel Circus drum and bollards. B03 and B14 inspect Harbour Parade and Western Esplanade. B05 and B24 confirm that Portland Terrace continues beneath the centre. Traffic signals and crossing details remain incomplete.
- [Watermark](precinct-south.md) and [the lower walk](precinct-walk.md). B06 to B10 show the amphitheatre, town walls, garden, dry fountain, recessed restaurant terraces and steel screen. B15 follows the raised path. B23 gives a clear view of the Showcase sign behind the tree in B10. Signs use a mixture of tenant dates. The restaurants need lighter interiors and more activity. The existing ground still meets parts of the new stonework abruptly.
- [Footbridge and car park](precinct-link.md). B11, B12 and B22 show the street markings, bollards, overhead lattice, glazing and internal braces. B13 resolves the stair previously hidden by the hotel. The southern car park references predate the hotel. B16 checks the overall composition.
- [Bargate](precinct-bargate.md). B17 to B19 show both elevations and a clear sightline through the passage. The vault is dark. The northern towers and stepped returns need further work.
- [Studio 144](precinct-gallery.md). B20 and B21 show the gallery, theatre and the line of bollards interrupted by Guildhall Place. The gallery roof and angled theatre opening remain unresolved.

## Evidence and grades

The [local comparison](../../runs/precinct/photos.html) pairs 31 reference panels with Unreal views. It uses multiple angles and different eras. Each panel links to its source. A missing local photograph falls back to its online source. No third-party photograph is required to regenerate the mesh. Camera directions approximate the originals and the fitting photos are not an independent validation set.

The audit reviews 12 of the 246 district IDs. Seven are in the new architectural pass. Five use [earlier Portrait renders](precinct-portrait-review.md). The P grade applies to a reviewed public elevation only. Eight changed from B to P. The other 238 district IDs remain B, including 234 that did not receive a new review. The city totals are 93 P, 511 B, 4,364 C and 10 D. The 4,966 records outside this review are unchanged. Original v2 measurements remain available separately from the subsequent roof checks.

| Evidence | Photographically Matched | Recognisable with work outstanding |
|---|---|---|
| SurveyPrecinct03 | C103 Above Bar entrance, C049 plaza frontage, C055 crossing, C060 Bargate south | C056 car park, C213 gallery, C217 theatre |
| SurveyPortrait02 | C176 Prudential, C170 Park House, C239 Cafe Parfait, C216 Guildhall central portico | C181 Slug and Lettuce |

## Verification

The exporter checks source hashes and retains the vertices, corner colours, UVs and extra glazing coordinates on unaffected faces. It retires 69,796 triangles across five existing meshes and adds 383,631 across ten meshes. The net change is 313,835. The new level stores 15 meshes, two materials, a map and a driving grid. A separate process reopened it and verified the inventory, material assignments, actors, foliage and sky against the parent and declared changes. The captures use identical cameras at 3200 by 2400 pixels.

The former continuous frontage blocked Portland Terrace. The correction reclassifies 1,471 solid half-metre cells inside C103 as road. The ground heights are byte-identical. A separate 7,978 previously empty cells protect stairs, beds and street furniture. A check at 6,800 positions covers both lanes and the two 8 m approaches along the mapped bend. Three horizontal sections of the new north mesh at 11.3, 13.9 and 15.1 m ODN clear a 6.6 m wide corridor. The installed game passed the existing 16 driving checks. These checks do not include a continuous driven traversal of this tunnel. The pedestrian decks are visual models above a single driving surface.

| LiDAR check | Samples | Median absolute elevation error, old to new | Absolute differences over 3 m | Median relative error, old to new |
|---|---:|---:|---:|---:|
| Westquay North | 36,077 | 0.71 to 0.6584 m | 8,058 to 7,541 | 2.78 to 2.82 m |
| Westquay South | 5,443 | 0.46 to 0.46 m | 129 to 129 | 0.54 to 0.54 m |

All inset cells registered hits. The relative test subtracts a single building datum from the model and compares against the local above-ground heights. Terrain varies by 11.86 m under the north mall. The slight deterioration in that measure and the excess residuals keep the roof review open. Do not infer service deck accuracy from the entrance grade.

## Frame timings

RTX 4090, i7-14700K, 1270 by 830 editor viewport, VSync off, 50 fps cap, 180 samples at each pose per level. Median frame time was 20 ms at every pose. The cap prevents an uncapped FPS conclusion. Between 161 and 180 frames per sample contained base pass work. The largest GPU increase was at Arundel Circus. Peak local GPU memory across these views rose from 4,443.5 to 4,504.2 MB.

| Camera | Parent GPU median (ms) | New GPU median (ms) | New GPU p95 (ms) |
|---|---:|---:|---:|
| Above Bar | 10.04 | 10.12 | 10.75 |
| John Lewis | 5.84 | 7.09 | 7.85 |
| Harbour Parade | 8.56 | 8.59 | 9.20 |
| Arundel Circus | 7.32 | 11.13 | 12.01 |
| Portland Terrace | 7.04 | 7.70 | 8.32 |
| Watermark | 9.35 | 9.69 | 10.36 |
| Bridge approach | 10.94 | 11.30 | 11.83 |
| Aerial | 17.45 | 17.79 | 18.45 |

## Reproduce on the prepared Windows machine

Start at the repository root with the [City Centre](README.md), [Portrait](portrait.md) and [Grove](grove.md) outputs, including SurveyCentre10's audit and roof comparison, the SurveyPortrait02 review, SurveyGrove04 and its parents in both projects, the matching saved mesh manifests, local v2 and survey inputs, both Python environments and Chrome with the local Playwright install. Use a fresh suffix. Each run updates the shared precinct staging folder. Keep the archived source photographs under runs if available. All photographs, screenshots, profiling data and Unreal packages remain local.

```powershell
$level='SurveyPrecinct04'
$project="$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_precinct.ps1 -Level $level -Baseline -Profile
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_precinct.ps1 -Level $level -Profile
.venv/Scripts/python.exe scripts/audit/precinct_review.py $level
.venv/Scripts/python.exe scripts/audit/precinct_grades.py $level
node scripts/audit/test_benchmark.mjs --precinct
node scripts/audit/test_precinct.mjs $level
```

Inspect the photos and before/after pages for changes before adopting the recorded grades. For a visual revision, update the decisions in precinct_grades.py. Use -Recapture with the existing matching stage to repeat a capture, optionally selecting -Cameras B01_B04. Use -ProfileOnly to repeat the timing run. These last commands install the checked level and update the two desktop shortcuts. Previous shortcuts are saved in the level's run directory. Manual browser reviews remain associated with their original audit.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level $level -CheckDrive -UpdateShortcut
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/photo_shortcut.ps1 -Level $level
```
