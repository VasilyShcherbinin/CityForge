# Southampton · the 64 Quay03 suspects

[Interactive review](../runs/suspects/index.html) · [Latest building audit](../runs/quality/Survey03/index.html) · [Street comparisons](../runs/suspects/streets.png) · [Landmark comparisons](../runs/suspects/landmarks.png)

Open **Drive Southampton** or `/Game/CityForge/Survey03/L_Survey03`. The study starts with [Quay03](QUAY.md) and retains its original audit. In the latest audit, filter by **Quay03 suspects (64)** for the original set or **Survey follow-up** for unresolved cases. All 64 passed the footprint and face-range checks. Their original D grades came from median height discrepancies above 3 m.

## Decisions

| Original suspects | Treatment | Evidence |
| ---: | --- | --- |
| 31 | Pitched brick townhouses with dormers or full third storeys, window guards, porches and bin stores. Five additional mapped neighbours complete the rows. | [Centenary Quay plans and finished frontage](../studies/ocean-village/woolston-rows.md). 439 of 451 inset returns were below 1 m. The older survey cannot validate the completed homes. |
| 3 | Open masonry at Canute’s Palace and Water Gate Tower, a steel caisson for the dry dock. | [Heritage records and eight photos](../studies/ocean-village/watergate.md). No continuous roof to score. |
| 4 | Holyrood clock tower, Westquay footbridge, Cross House and Hoglands Park pavilion. | [Photographs and sources](../studies/ocean-village/special-sites.md). Elevated decks, small roofs, open sides and tree cover confound the old test. |
| 16 | Distinct roof plates with incremental upper volumes, windows, sill bands and service housings. | [Site evidence](../studies/ocean-village/suspect-evidence.json) and [hand-interpreted plate masks](../scripts/unreal/survey_blocks.py). Elevation groups are measured. Individual openings, pitches, plant, entrances and colours are estimates. |
| 10 | Geometry retained, D pending dated evidence. | [Read the site notes](../studies/ocean-village/suspect-evidence.json) and check the individual camera pairs. |

There are 54 revised D records and five extra neighbours. They are all provisional C. No new building is certified photorealistic. The review retains each original footprint, source identity and fit. The seven special structures have new foundations or supports where appropriate. Other replacements retain the existing foundations. All 13 edited mesh chunks preserve 1,431,112 faces and their vertex coordinates, normals, colours and UVs. Exact matching retires 34,317 faces including obsolete trim. Nine additional meshes contain 334,503 triangles. The three edited original chunks that lost five triangles on initial import still show the same total loss. The build checks each new LOD against the corresponding Unreal parent after subtraction. It requires exact counts on all additions.

## Roof checks

The following numbers cover only the 16 stepped buildings. The original flags compare to above-ground heights on a flat building datum. The paired check uses metres ODN at identical pixel centres, adding each cell’s terrain height to the archived surface height. The two tests can give different numbers on sloping sites. This is fit to modelling data, not independent validation.

| Measure | Quay03 | Survey03 |
| --- | ---: | ---: |
| Mean absolute error across 21,105 shared inset cells | 6.42 m | 2.88 m |
| Inset cells over 3 m | 13,990 | 4,796 |
| Median of 16 site medians | 3.94 m | 0.67 m |
| Mean absolute error across 25,165 shared full-footprint cells | 6.94 m | 3.44 m |
| Full-footprint cells over 3 m | 17,255 | 6,731 |

The largest gains come from separating towers and low wings. At the police station, [Peter Facey’s photograph](https://commons.wikimedia.org/wiki/File:Southampton_Central_Police_Station_-_geograph.org.uk_-_2293406.jpg) supports pale framed glazing over a red-brick base. The [East Park campus view](https://commons.wikimedia.org/wiki/File:Southampton_Solent_University_East_Park_Terrace_Campus.jpg) informs the ribbon glazing. Both are modelling inputs. Some generic masses, incorrect neighbouring buildings, plain roof surfaces and the dark edge of the mapped area remain visible. Moxy’s northern strip and Austen House’s partly open courtyard require further work. Above Bar, Quilter, Nelson Gate and several other buildings still have more than 25% large differences.

The ten unresolved records are Marine Parade, Bugle Street, Canal Walk, 27 Carpathia Drive, Mortimer Road, Paget Street, Winton Street, two around St Mary’s Place and a Woolston garage. Their small sample counts, possible changes over time or unclear rear extents make the correct form uncertain. Near-ground returns alone do not establish demolition.

## Validation on 30 December 2026

UE 5.9 saved and reopened Survey03. All 92 Ocean Village tests passed. Chrome decoded 39 before-and-after pairs and verified the site selections, filters and linked audit. Both the installed Survey03 and the previous Quay03 passed 16 standalone driving checkpoints with the revised plugin. The Survey03 Harbour Parade sweep passed in both lanes. Both desktop shortcuts were backed up and changed after the new level passed its checks.

[Review the unresolved cases](../runs/suspects/index.html#pending) or [open the per-site CSV](../runs/suspects/review.csv). The CSV includes the five adjacent houses with the original suspect flag set to false. Paired errors are blank for sites without comparable roof evidence.

## Replay

Begin with both projects at Quay03, the [Drive build environment](UNREAL_DRIVE.md), the pinned v2 source files and the generated Quay03 manifests and audit. Close editors using those two projects before rebuilding the plugin. Choose a fresh Survey level for geometry changes. The latest outputs under runs/suspects and Saved/Survey are working files.

```powershell
$env:PYTHONUTF8 = '1'
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/build_drive.ps1 -Engine D:\UE_5.9 -LocalSdk
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/run_empress.ps1 -Level Survey03
node scripts/audit/test_survey.mjs
.venv/Scripts/python.exe -m pytest tests/ocean -q
$target="$HOME\Documents\Unreal Projects\SouthamptonMap\SouthamptonMap.uproject"
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/install_empress.ps1 -Level Survey03 -Project $target -UpgradeDrive
```

Use `-Recapture` for the same completed source level. The browser test needs Chrome and [Playwright](BUILDING_QUALITY.md). No network access or original photographs are needed to generate the geometry. Camera views are visual diagnostics. In rows and groups the same camera may cover multiple IDs. The before/after poses are identical. The [audit script](../scripts/audit/suspects.py) verifies all original inset hits before publishing the revision. Local `checks.json` holds both inset and full metrics, including raw diagnostic values where a roof comparison is inappropriate.

Only Survey maps load a level-local ground file. Reclassifying the old Westquay block and keeping the piers solid changes 706 half-metre cells, 144 on the road. The other cells and the elevation grid are preserved. The installer checks for the known previous plugin or an identical new plugin. It backs up the two previous files under runs/suspects/PreviousDrive when upgrading the local Quay03 installation. Other installations can use identical fresh builds of CityForgeDrive in both projects.

Run the [standalone validation](UNREAL_DRIVE.md#rebuild) using `/Game/CityForge/Survey03/L_Survey03` and `-log=SurveyValidation.log`. Check the 16 handling checkpoints, `CityForge Harbour Parade clearance=1` and `CityForge Drive checks passed=1`. The bridge check samples 49 vehicle centres in each lane with the pawn collision footprint. This is a clearance check, not a full driven route. After verification, repeat installation with `-UpdateShortcut` to back up both desktop links under runs/suspects. To revert, restore those links with their original names. Previous maps retain the previous driving grid.

Map © OpenStreetMap contributors, ODbL. Contains Environment Agency data © Environment Agency copyright and/or database right 2022, OGL v3.0. Reference images are excluded from the repository.
