# Phase 1 | Above Bar Street and Guildhall Square

[Drag to compare](../../runs/benchmark/index.html) | [Five pairs](../../runs/benchmark/before-after.jpg) | [Verification](../../runs/benchmark/SurveyBenchmark04/verified.json)

## What changed

SurveyBenchmark04 derives from [SurveyCentre10](README.md). The New York examples informed the daylight, depth of shopfronts and autumn canopy. Southampton evidence still determines the buildings. The two views in each pair have identical coordinates, field of view and framing, 1.65 m above terrain. Unreal captured them at 3200 x 2400 in separate editor sessions. Screenshots, texture sources and generated packages stay local.

- Morning light comes from the south-east at 30 degrees elevation, 49,800 lux and 5650 K. The close contact shadows, skylight, haze and fixed exposure balance the two sides of the street. This is an art-directed study, with no time or date claim.
- [CC0 surface scans](benchmark-textures.md) supply colour, normal and roughness. The brickwork keeps the original building colours. Walls use metric projection to avoid seams from the integer offsets removed by the original UV exporter. Limestone and concrete flags stand in for local stone. Some paving still uses the original generator's material on adjoining strips.
- Glazing uses the existing opening coordinates for the upper floors. Wide shop panes use world coordinates and the viewing ray to simulate shallow interiors. These are opaque shaders with reflections and emissive detail. Interior layouts are inferred and cannot be entered.
- The new layer adds fittings on 12 buildings using the Centre outlines and wall samples. See [Above Bar observations](highstreet-research.json) and [north end evidence](top-research.json). The photos show tenants and signs from different years. The original building grades are unchanged.
- The 33 new obstacle footprints cover benches, bins, lamps, cycle furniture, planters and crossing beacons. Positions are estimates. The [former White House photos](https://www.pubsgalore.co.uk/pubpictures/54772/) inform the crossing. Markings follow the terrain 5 mm above the asphalt and use the worn road paint shader. The kerb remains raised.
- Lighting, shared surface families, the four replacement tree crowns and one refined pedestrian variant apply throughout this separate map. Street details and retail interiors concentrate on Above Bar and Guildhall Square. Original assets, building shells and driving elevations are unchanged. The new obstacles occupy 163 previously empty half-metre cells. No road or parking cell changed.

## Visual review

| Camera | Observations after reopening |
| --- | --- |
| B01 Prudential Buildings | Fanlight, door details and separate fascias are visible. The foreground pedestrian is still stylised. |
| B02 Park House | Tree shadows break up the road. The east-facing camera looks into shade, with less contrast on the signage. |
| B03 Guildhall Square | The sun picks out the portico. The centre stays open between the planters. Both wings remain simplified. |
| B04 Cafe Parfait | The crossing sits flush in the final view. The recessed black frontage is dark in backlight. The kerb and tactile landing need further work. |
| B05 Above Bar Street | More light passes between branches. Repeated static people, planters and the lack of moving traffic remain visible. |

## Performance

The RTX 4090 and i7-14700K ran Unreal 5.9 in offscreen editor game view at 1270 x 830, 100% resolution, with a 72 fps cap. Each sample is 180 frames of a small yaw sweep after warm-up. The captured PNGs have a higher resolution than this timing viewport. Both maps reached the cap at the median. Compare GPU time to see the additional cost.

| Camera | GPU before (ms) | GPU after (ms) | GPU after p95 (ms) | Frame after p95 (ms) |
| --- | ---: | ---: | ---: | ---: |
| B01 | 4.90 | 9.48 | 10.19 | 13.90 |
| B02 | 4.87 | 8.29 | 9.38 | 13.91 |
| B03 | 4.87 | 10.16 | 10.85 | 13.89 |
| B04 | 4.95 | 5.12 | 5.55 | 13.89 |
| B05 | 4.96 | 7.03 | 7.67 | 13.89 |

Peak local GPU memory reported by Unreal was 4,305 MB before and 4,240 MB after. B03 had the highest median GPU cost. The scene changes were measured together, so these samples cannot isolate the cost of a particular shader or light. Profile the square before extending this treatment. The numbers do not predict full-screen driving performance. An earlier uncapped test had only 156 frames with a base pass at B05, below the project's 160-frame threshold. Both levels were resampled with the same cap.

## Reproduction

Start in the prepared Windows checkout with SurveyCentre10, its Saved/Centre inputs, the extracted v2 viewer, the earlier drive grid and the Python environments from the [centre replay](README.md#replay). The runner expects D:/UE_5.9 by default and accepts an alternate -Editor executable. Use a fresh level suffix for each build. The first texture build downloads about 168 MB, then uses verified cache entries.

~~~powershell
$level = 'SurveyBenchmark05'
$runner = 'scripts/unreal/run_benchmark.ps1'
powershell -NoProfile -ExecutionPolicy Bypass -File $runner -Level $level -Baseline -Profile
powershell -NoProfile -ExecutionPolicy Bypass -File $runner -Level $level -Profile
.venv/Scripts/python.exe scripts/audit/benchmark_review.py $level
node scripts/audit/test_benchmark.mjs
.venv/Scripts/python.exe -m pytest tests/ocean -q
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level $level -CheckDrive -UpdateShortcut
~~~

Use -Recapture on the matching saved level for fresh stills and -ProfileOnly for new CSV samples. Add -Baseline to target the parent. -LookOnly builds a lighting and glazing experiment without the street layer and is excluded from installation. The review requires the matching staged inputs, five complete pairs, the original profile CSV files and the same hardware and settings for both runs. The installer verifies the parent assets and drive plugin, copies the reviewed files and checks the standalone game before updating Drive Southampton. The old shortcut is backed up under the level's run directory. Citywide Quality keeps the previous building audit.
