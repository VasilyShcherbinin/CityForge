# Old Town street photographs and Unreal review

SurveyOldMatch06 follows [SurveyOldCore03](../old-core/README.md). The
selection freezes all 200 Approximate IDs from the 283 Old Town records.
Camera numbers use the original district order, so there are gaps. Each
ID has an Unreal pair from the same pose. Nine additional views cover
specific details, with two more for the control street and aerial context.

## Findings

| Outcome | Replaced body | Added detail | Unchanged |
| --- | ---: | ---: | ---: |
| Photographically Matched | 9 | 1 | 0 |
| Recognisable | 33 | 10 | 0 |
| Approximate | 10 | 5 | 132 |

Of these 200, 190 still need work to reach Photographically Matched.
The district now has 13 P, 122 B, 147 C and 1 D. The 4,978 city records
include 126 P, 608 B, 4,235 C and 9 D. All 4,695 outside Old Town retain
their previous assessments.

A match covers the photographed face in its documented period. Each
street file records sources, face, era, camera and omissions. See
[review.json](review.json) for the visual decision per changed ID. The P
decisions require two different links, direct evidence, a dedicated camera
and a passing roof check. The evidence and reopened renders have to agree
on identifying features. Rear walls, interiors, exact stone patterns and
temporary fittings can still be inferred. Reference photographs stay external.

| Camera | Matched subject | Details checked |
| --- | --- | --- |
| M016 | Red Funnel Terminal 1 | Apron ticket hall, red bands, circular lights and projecting entrance |
| M041 | Quilter's Vault | High Street rubble wall, lintel, boarded opening, bars and fence |
| M108, M114 | 38 and 40 Bugle Street | Sash axes, cornices, door surrounds, fanlight and pipes |
| M116 | Westgate Street | Yellow oriel, transom and brick base beside the stair |
| M146 | St Francis House | Castle Way window pairs, contrasting base, entrance and lettering |
| M187 | Queensway | Texaco canopy, pumps and pylon. Prices and hose shapes remain unresolved |
| M230 | Castle Chambers | Arches, projecting entrance, lettering, paired windows and dormers |
| M256, M274 | Forest View | Two white frontages, arched entries, upper lights and dormers |

The 43 B decisions have identifiable elevations with visible discrepancies.
For example, Shanghai 1814 still needs more relief at the splayed corner,
a lighter base and a check of the street rack and neighbouring gap. Fifteen
edited sites have only group evidence. For the other 132, use the gallery's
Pending filter or [pending](pending/) to see the precise missing view.
94 have research leads. Verify the address, orientation, date and adjoining
bays before relying on any lead. Start with 125 High Street, Bargate House
and the Travelodge. Group resemblance alone cannot resolve footprint splits.

## Geometry and driving

The procedural export retires 135,821 earlier triangles across the inherited
batches and generates 512,983 triangles. It preserves source coordinates
and separates the replacement and added detail sets. A repeat export gave
identical geometry metadata, triangle arrays and site descriptions. The
37 study meshes, level and ground data were verified after installation.

Across the 68 edited sites all 20,890 inset Environment Agency roof samples
had a hit. Cell-weighted mean absolute height error fell from 1.76 m in
v2 to 0.94 m. Samples over 3 m fell from 3,602 to 1,282. This comparison
uses the original v2 geometry. The paired images instead use the last
installed parent. M103 on Westgate Street has a worse median than v2.
Roof agreement cannot establish frontage accuracy.

The 227 obstacle footprints changed 537 unclassified ground cells to solid.
No road, parking or height samples changed. Existing trees retain their
transforms. Westgate's planted island would conflict with a mapped road,
so it remains missing. The Texaco island remains excluded from driving.
The standard drive checks do not exercise every edited frontage.

Unreal still reports near-zero tangents or binormals in inherited plain,
paint, stone and tile batches and new paint and plain batches. The exporter
adjusted 17 triangles for half-precision UV collapse. Independent inspection
of the eight new FBX batches found positive areas, unit normals and valid
UV areas before and after half conversion. No associated shading defect was
apparent in the inspected views. The import warnings remain unresolved.

## Performance

UE 5.9.0, RTX 4090, i7-14700K. Offscreen editor viewport 1270 x 830,
VSync off, 180 frames per view with the same small camera pan. Values
are parent / revision. Frame and GPU columns are milliseconds.

| View | Median | p95 | GPU median | GPU p95 | Peak local MB | Base pass samples |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bugle | 8.345 / 8.478 | 9.777 / 9.906 | 8.093 / 8.201 | 8.629 / 8.806 | 4591 / 4628 | 174 / 176 |
| Westgate | 8.334 / 8.336 | 9.609 / 9.655 | 8.010 / 8.100 | 8.638 / 8.681 | 4566 / 4603 | 176 / 175 |
| Aerial | 8.334 / 8.333 | 8.340 / 8.337 | 5.347 / 5.452 | 5.987 / 5.882 | 4591 / 4628 | 145 / 147 |

The 8.33 ms floor and incomplete base pass sampling limit comparisons.
These measurements do not predict full-resolution driving frame rates.

## Replay

Keep the parent poses for OldTown, OldPort, OldWest and OldCore available.
Use the [parent guide](../old-core/README.md) for the earlier dependencies.
The exporter uses runs/street-venv and the audit uses .venv.

Start in the CityForge root with the parent study, its local export batches,
v2 model, terrain, verified audit, and Python environments prepared. Pick a
fresh level suffix when revising. The runner refuses to overwrite a map.
Pin once and retain the baseline. Inspect the paired PNGs before publishing.

```powershell
$level = 'SurveyOldMatch06'
$py = '.venv/Scripts/python.exe'
$scope = '.agents/skills/cityforge-improve-area/scripts/scope.py'
& $py $scope --level SurveyOldCore03 --area OldTown --out runs/oldmatch/baseline.json
& scripts/unreal/run_oldwest.ps1 -Level $level -Baseline
& scripts/unreal/run_oldwest.ps1 -Level $level
& scripts/unreal/run_oldwest.ps1 -Level $level -Profile
& $py scripts/audit/oldport_review.py $level
& $py $scope --level $level --verify runs/oldmatch/baseline.json
& $py -m pytest tests/ocean -q
```

Open `runs/oldmatch/index.html` for 211 paired views and the individual source
links. The level folder holds `old-match.csv`, `verified.json`, PNGs and
`performance.json`. The full city register is in
`runs/quality/SurveyOldMatch06/all-buildings.html`. For the verified project
with its existing parent chain and shortcuts, deploy using the following.

```powershell
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
& scripts/unreal/install_finish.ps1 -Project $project -Level $level -CheckDrive -UpdateShortcut
& scripts/unreal/photo_shortcut.ps1 -Level $level
```

The installed level passed all 16 drive checks. The editor reopened all
37 study meshes with no dirty packages.

The level is `/Game/CityForge/SurveyOldMatch06/L_SurveyOldMatch06`. Both
previous shortcut targets are backed up in the local level folder.
