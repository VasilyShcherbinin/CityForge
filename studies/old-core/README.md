# St Michael's Square, Bugle Street and High Street

SurveyOldCore03 inherits SurveyOldWest03 in UE 5.9. The K numbers index the
same 283 Old Town IDs as the original O cameras. Compare the two saved maps
with the K cameras. Their angles differ from the original district survey.

## Building decisions

* The 40 primary comparisons cover 22 replacement bodies, 14 new frontages
  on retained High Street shells and four context checks. K125, K134, K152
  and K166 retain their geometry and grade. The gallery includes a 41st
  entry for existing St Michael's Church, used for the square and aerial
  views. Tudor House serves as a control.
* The four evidence registers link the original photographs and describe
  what was visible, what changed and which details remain uncertain. The
  tenancy dates vary. Address records inform some fascia text. No reference
  images or third-party textures are distributed here.
* After review 16 are Recognisable, including St Joseph's which already
  held that grade. Twenty group-based edits and four contextual properties
  remain Approximate. No new photographic matches. Old Town now has 3
  Photographically Matched, 79 Recognisable, 200 Approximate and 1 Suspect.
  The city totals are 116, 565, 4288 and 9 respectively. All 4695 IDs outside
  Old Town are unchanged.
* Compare the former bank with the [street corner](https://www.geograph.org.uk/photo/5050148)
  and [High Street elevation](https://www.geograph.org.uk/photo/5050182).
  The first version exposed a gable above the parapet and left the steps
  suspended. The revised hip and solid steps fix these. Heraldry, shop
  interiors and lettering remain schematic. The tree beside the former
  fish market remains in place. Use K148 and Market to see both ends.
* The Simnel Street photograph shows a plain wall and a glimpse of the
  yard. K181 faces the yard to show the inferred shutters. Their count,
  service bins and the photographed access barrier need better coverage.
  The timber elevation at K159 is in deep shade. The housing around Blue
  Anchor Lane needs closer planting and doorway references.

## Geometry and checks

The four builders emit 103,156 triangles including the frontage layers.
This is the generated batch size before subtracting retired geometry.
Reassembling it reproduced geometry.json, geometry.npy and site.json byte
for byte. The inherited sky, tree transforms and instance counts were
checked on reopening. New drive obstacles mark the bank stairs and the
restriction sign. The grid check rejects overlaps with roads.
Four retained outer batches (paint, plain, stone and tile) still generate
FBX tangent or binormal warnings. No such warnings appeared for the new
architectural batches.

For the 22 replacements the same 2870 inset Environment Agency survey
samples hit both v2 and revised roofs. Weighted mean absolute error fell
from 1.59 to 0.85 m and errors over 3 m fell from 428 to 106. Individual
buildings vary. Woollen Hall's median increased from 0.67 to 1.27 m.
The frontage-only edits retain the old roofs. The fish market's stepped
court and back wing reduced its median error from 0.88 m in the second
trial to 0.27 m in the third. Inspect verified.json for per-ID results.

## Offscreen editor profiling

RTX 4090, Core i7-14700K, UE 5.9.0, VSync off, 1270 x 830 viewport.
Each cell compares SurveyOldWest03 then SurveyOldCore03, with a small pan
over 180 frames per view using identical poses.

| Camera | Median ms | P95 ms | GPU ms | Peak local MB | Frames reporting base pass |
| --- | --- | --- | --- | --- | --- |
| Bank | 8.334 / 8.335 | 9.36 / 9.62 | 7.97 / 8.06 | 4531 / 4595 | 176 / 175 |
| Street | 13.219 / 13.443 | 15.45 / 15.50 | 13.56 / 13.61 | 4523 / 4604 | 180 / 179 |
| Aerial | 8.333 / 8.333 | 8.34 / 8.34 | 5.32 / 5.39 | 4531 / 4596 | 148 / 143 |

This is one paired run. The 8.33 ms floor and incomplete base-pass samples
limit inference about uncapped frame rates. Full-resolution driving can
cost more. The street view showed the highest frame time in both runs.

## Replay

Start in the CityForge root with the parent study, its local export batches,
v2 model, terrain, verified audit, and Python environments prepared. Pick a
fresh level suffix when revising. The runner refuses to overwrite a map.
Pin once and retain the baseline. Inspect the paired PNGs before publishing.

```powershell
$level = 'SurveyOldCore03'
$py = '.venv/Scripts/python.exe'
$scope = '.agents/skills/cityforge-improve-area/scripts/scope.py'
& $py $scope --level SurveyOldWest03 --area OldTown --out runs/oldcore/baseline.json
& scripts/unreal/run_oldwest.ps1 -Level $level -Baseline
& scripts/unreal/run_oldwest.ps1 -Level $level
& scripts/unreal/run_oldwest.ps1 -Level $level -Profile
& $py scripts/audit/oldport_review.py $level
& $py $scope --level $level --verify runs/oldcore/baseline.json
& $py -m pytest tests/ocean -q
```

Open `runs/oldcore/index.html` for 49 paired views and the individual source
links. The level folder holds `old-core.csv`, `verified.json`, PNGs and
`performance.json`. The full city register is in
`runs/quality/SurveyOldCore03/all-buildings.html`. For the verified project
with its existing parent chain and shortcuts, deploy using the following.

```powershell
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
& scripts/unreal/install_finish.ps1 -Project $project -Level $level -CheckDrive -UpdateShortcut
& scripts/unreal/photo_shortcut.ps1 -Level $level
```

The installed level passed all 16 drive checks. The editor reopened all
21 study meshes with no dirty packages.

The level is `/Game/CityForge/SurveyOldCore03/L_SurveyOldCore03`. Both
previous shortcut targets are backed up in the local level folder.
