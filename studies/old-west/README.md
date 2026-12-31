# Western Old Town and High Street

SurveyOldWest03 builds on [SurveyOldPort03](../old-port/README.md). W numbers
follow the original pinned 283 Old Town IDs. This revision reviews 33 of them.
There are 21 full replacements, 10 street overlays and 2 retained neighbours.
Lighting, tree transforms, vehicle instances and terrain heights stay fixed.

## Evidence and camera guide

- [Lower Bugle Street](bugle.json) covers W048, 054, 056, 057, 059, 063 and 067.
  Compare [1A from Town Quay](https://www.geograph.org.uk/photo/6200602)
  against Quay and W048. The colonnade supports a railed deck beneath the
  fan mouldings. The central attic, two flanking stacks and lower offices
  follow the stepped roof survey. Compare the [listed entrance](https://historicengland.org.uk/listing/the-list/list-entry/1092095)
  against W063. The last iteration moved the door clear of the plinth and
  added panels. W056 shows the repaired stone wall on French Street and
  Register shows the [brick entrance court](https://www.geograph.org.uk/photo/7609876).
- [French Street](french.json) covers W045, 061, 062, 073 and 079.
  Compare [the school](https://www.geograph.org.uk/photo/4053017) and
  [Eagle Warehouse](https://www.geograph.org.uk/photo/4053018) to W061,
  W062 and Warehouse. The sign, gable bands, arches and balconies now
  distinguish these parcels. The dense planting in the reference is incomplete.
- [Westgate Street](gate.json) covers W101 to 104, 110, 113, 116, 118, 120,
  121 and 129. The [hotel study](https://www.pwp-architects.com/projects/leisure/the-pig-in-the-wall)
  informed the five-axis front, terrace, projecting sign and yard infill.
  Gate and Approach check the brick rear. The [yellow bay](https://www.geograph.org.uk/photo/7566215)
  and neighbouring oriels are grounded in shared views. Confirm the actual
  terrace divisions before upgrading individual houses.
- [High Street](high.json) covers W170, 173, 175, 176, 179, 180, 183, 185,
  189 and 199. Street checks shopfront continuity, Corner shows the Ottoman
  Kitchen entrance and Court looks into the recess beside Oasis Bar. The
  names represent different photographic dates. Several signs and the
  former bank's ornament are provisional. Outdoor seating remains incomplete.

No third-party photos are included. All cited photos were available for fitting.
The main cameras are approximations to the photographic views. The paired UE
captures use identical poses and exposure settings. Control looks back at
Harbour House. The remaining 250 Old Town records were outside this batch.

## Review and limitations

[Grading decisions](review.json) advance 15 buildings to Recognisable. None
advance to Photographically Matched. Of 283 Old Town IDs the result is 3
Photographically Matched, 64 Recognisable, 215 Approximate and 1 Suspect.
The citywide totals are 116, 550, 4,303 and 9 respectively. All other 4,945
records match the incoming audit. Next investigate the ambiguous W057 and
W059 entrances, W067 lower arch, W079 north balconies and W199 former bank.

The first trial caught two mismatched Bugle IDs. The exporter now rejects
edits outside the camera list. The second trial checked the corrected
Westgate return and identified an overlap at the Georgian threshold.
Only the third revision is intended for installation.

The exported study contains 70,093 triangles after removing 21,549 exact
parent faces, including obsolete overlays. A repeat export of the geometry
arrays, spans and site data was byte-identical. A fresh UE process checked
the saved meshes, material roles and placement. Four retained outer batches
still report small tangents and binormals. Earlier logs show the same
warnings on paint_00, plain_01, stone_00 and tile_00. No new study mesh
reported these warnings. The supplied source faces were preserved.

All 3,565 inset EA cells under edited IDs had roof hits. Large residuals
over 3 m fell from 578 in v2 to 196. The median of the per-ID absolute
error medians increased from 0.285 to 0.329 m. Ten IDs rose, particularly
small roofs on Westgate Street. W199 still has 72 outliers in 296 cells.
These are internal fitting checks using the original ODN datum. The before
pictures use the later port level. Roof fit alone does not establish a grade.

The terrace wall uses 33 collision samples. The grid comparison finds
23 changes from open to solid beside the hotel. No road, parking or height
bytes changed. The 16 standard driving checks do not drive every new street.
The buildings and ornamental details use the inherited driving grid.

## Performance

UE 5.9.0 offscreen editor, RTX 4090 and i7-14700K, 1270 by 830 viewport,
100 percent resolution, 180 frames per 0.6 degree sweep each side of centre.
174 to 180 frames recorded a base pass. Each pair is parent then revision.
These short runs do not predict game FPS.

| View | Frame median ms | Frame p95 ms | GPU median ms | GPU p95 ms | Peak local MB |
|---|---|---|---|---|---|
| Bugle W048 | 8.84 / 8.91 | 10.26 / 10.40 | 8.53 / 8.56 | 9.29 / 9.28 | 4545 / 4573 |
| High Street | 16.79 / 16.86 | 19.04 / 18.81 | 16.37 / 16.36 | 17.78 / 18.04 | 4571 / 4567 |
| Aerial | 17.63 / 18.07 | 19.99 / 20.55 | 17.09 / 17.79 | 19.21 / 19.27 | 4571 / 4568 |

## Replay

Start in the CityForge root with the parent study, its local export batches,
v2 model, terrain, verified audit, and Python environments prepared. Pick a
fresh level suffix when revising. The runner refuses to overwrite a map.
Pin once and retain the baseline. Inspect the paired PNGs before publishing.

```powershell
$level = 'SurveyOldWest03'
$py = '.venv/Scripts/python.exe'
$scope = '.agents/skills/cityforge-improve-area/scripts/scope.py'
& $py $scope --level SurveyOldPort03 --area OldTown --out runs/oldwest/baseline.json
& scripts/unreal/run_oldwest.ps1 -Level $level -Baseline
& scripts/unreal/run_oldwest.ps1 -Level $level
& scripts/unreal/run_oldwest.ps1 -Level $level -Profile
& $py scripts/audit/oldport_review.py $level
& $py $scope --level $level --verify runs/oldwest/baseline.json
& $py -m pytest tests/ocean -q
```

Open `runs/oldwest/index.html` for 44 paired views and the individual source
links. The level folder holds `old-west.csv`, `verified.json`, PNGs and
`performance.json`. The full city register is in
`runs/quality/SurveyOldWest03/all-buildings.html`. For the verified project
with its existing parent chain and shortcuts, deploy using the following.

```powershell
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
& scripts/unreal/install_finish.ps1 -Project $project -Level $level -CheckDrive -UpdateShortcut
& scripts/unreal/photo_shortcut.ps1 -Level $level
```

The level is `/Game/CityForge/SurveyOldWest03/L_SurveyOldWest03`. Both
previous shortcut targets are backed up in the local level folder.
