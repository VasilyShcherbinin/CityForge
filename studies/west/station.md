# Southampton Central Police Station

## SurveyStation06 photographic review

**Photographically Matched (P) for the March 2011 public entrance.**
See the [photographic decision](station-match.json) and
[source details and hashes](station-photos.json). The local
[comparison](../../runs/station/fit/index.html#Facey) switches between
Peter Facey's photograph and the installed SurveyStation04 baseline.
The right side always shows the revised Unreal capture.

Three level cameras fit the visible frame corners in Geograph 2293425,
2293418 and 2293406. The page crops the bottom of the tall renders to
match the composition without warping the images. These are approximate
fits using modelling references. The other eight views retain the original
cameras. The road and the planted foreground in Flank and Crossing visibly
differ from the 2011 junction. The grade applies only to the entrance.

The earlier glazing was too green and the fins projected too far.
The new screens have a separate blue-grey material, slender supports,
louvres and a contrasting lower strip. The white entrance portal is lower
and narrower. Three rows of opening groups on the long wall follow
the oblique photograph, with the obscured lower courses inferred.
The new approach includes a sloping return, rails, a wider stair,
sign, lamp, young trees and posts. The ramp geometry is illustrative
and has no accessibility certification. The upper reflections remain
brighter than in the reference. See the decision for other limits.

The new station and approach have 28,012 triangles compared with 18,634
in SurveyStation04. Median roof distance stayed at 0.49 m over 4,033
shared cells, with 239 differences over 3 m and four apron misses.
The 237 new obstacle cells leave all mapped road cells and terrain
heights unchanged. The level builds from SurveyTower02 to avoid
stacking two replacements. It checks the live inventory and compares
captures and audit rows against SurveyStation04.

## SurveyStation04 baseline

The station is one mapped building, `way/190710068`. Its parent is
[SurveyTower02](../city-centre/tower.md). The fourth trial, SurveyStation04,
takes the exterior from C (Approximate) to B (Recognisable).
The original v2 model, audit flags and source photographs remain separate.

## What changed

The old model repeated a square window grid across the end and put a brick
storefront in place of the public steps. The replacement has an open crown,
a recessed curtain wall with alternating fins, two nested entrance frames,
a bronze and glass window pattern on the long side and horizontal strips on
the opposite return. The brick wing steps down towards the street. The
approach includes the raised sign, stair landing, rails and steel posts.

Use the Entrance and Junction views to compare the silhouette, Approach for
the doors, Frontage and Return for the two long faces, Louvres for fin depth
and Roof and West for the less certain elevations. All eight cameras use
the same inherited daylight in both captures. The first trial projected
the upper block too far forward. Moving the east frame back 3.52 m kept
the steps outside the glazed recess and better matched the measured
roof edge. Later passes shortened the stair to stay inside the drive
boundary and replaced the false office reflections in the lobby with
transparent panes over a shaded backing.

The western end repeats the eastern screen as an inference. The glazing
colour, individual bay spacing, sign artwork, stairs, low roofs and
rooftop equipment are approximations. The present junction, planting,
road markings and accessible route still differ from the photographs.
There is no claim of an exact photographic match or an interior survey.

## Evidence

The following Geograph photographs were viewed on Wikimedia Commons
under [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/).
They are visual references only. Original images stay out of version control.

| View | Photographer and date | Evidence |
|---|---|---|
| [Entrance](https://commons.wikimedia.org/wiki/File:So%27ton_Central_Police_Station.jpg) | Peter Facey, 4 March 2011 | Open crown, staggered fins, sign and rails |
| [Junction](https://commons.wikimedia.org/wiki/File:Southampton_Central_Police_Station_-_geograph.org.uk_-_2293406.jpg) | Peter Facey, 4 March 2011 | Stair width and relationship to brick wing |
| [Long frontage](https://commons.wikimedia.org/wiki/File:Southampton_Central_Police_Station_-_geograph.org.uk_-_2293418.jpg) | Peter Facey, 4 March 2011 | Six rows and offset bronze panels |
| [Opposite return](https://commons.wikimedia.org/wiki/File:Southampton_Central_Police_Station_-_geograph.org.uk_-_2293434.jpg) | Peter Facey, 4 March 2011 | Horizontal slots and stepped massing |
| [Distant elevation](https://commons.wikimedia.org/wiki/File:Southampton_Central_Police_Station_-_geograph.org.uk_-_3321393.jpg) | Peter Facey, 5 February 2013 | Relative heights and end projection |
| [Road approach](https://commons.wikimedia.org/wiki/File:Southampton_Central_Police_Station_-_geograph.org.uk_-_3463348.jpg) | Alex McGregor, 17 May 2013 | Scale from the road and planting |
| [Evening](https://commons.wikimedia.org/wiki/File:Southampton_Central_Police_Station_-_geograph.org.uk_-_8421848.jpg) | John Lucas, 30 September 2026 | Later check on outline and glazing |

## Geometry and checks

Six shared Survey batches contained 18,690 old station triangles. The
exporter matches their exact oriented centimetre coordinates in the active
Survey, Centre and Precinct files, then checks the retained positions,
colours and UV channels. It adds 18,634 triangles in seven material groups.
The drive grid stays byte-identical. The apron check samples exported
triangle corners in the outer approach against the 50 cm grid.

Vertical rays use the original OSM boundary inset 1.5 m and the pinned
Environment Agency 1 m surface elevations in ODN. Of 4,037 valid cells,
4,033 intersect both meshes. Four fall on the exposed apron beyond the
shorter steps. One of those has a high return near the sign. Keep all four
in the coverage report. The earlier audit counted 812 errors above 3 m
using the pre-export mesh. Here the parent is measured from its FBX
coordinates and 810 exceed the strict threshold.

| Metric on 4,033 shared cells | SurveyTower02 | SurveyStation04 |
|---|---:|---:|
| Median absolute difference | 0.63 m | 0.49 m |
| Mean absolute difference | 2.39 m | 0.92 m |
| Differences over 3 m | 810 | 240 |

## Replay the photographic pass

Use the prepared Windows UE 5.9 workspace. The original baseline and
its replay instructions are in commit `8d8d80c`. Keep the staged Survey,
Centre and Precinct FBX files and the Tower02 and Station04 levels,
captures and quality registers. Keep the v2 GLB and report, project
virtual environment, street Blender Python and Playwright from the
preceding passes. Run from the repository root with a fresh level suffix.

The three original photographs stay local. When restoring a checkout
download only the missing images. The review checks each SHA-256.

```powershell
$level = 'SurveyStation06'
$scope = '.agents/skills/cityforge-improve-area/scripts/scope.py'
$pin = 'runs/station/photo-pin.json'
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
$photos = Get-Content studies/west/station-photos.json -Raw | ConvertFrom-Json
$prefix = @('0/0f','4/4f','3/32')
New-Item runs/station/refs -ItemType Directory -Force | Out-Null
for ($i = 0; $i -lt 3; $i++) {
    $file = "runs/station/refs/" + $photos[$i].file
    $name = ($photos[$i].url -split 'File:')[-1]
    if (!(Test-Path -LiteralPath $file)) {
        Invoke-WebRequest "https://upload.wikimedia.org/wikipedia/commons/$($prefix[$i])/$name" -OutFile $file
    }
    if ((Get-FileHash -LiteralPath $file).Hash -ne $photos[$i].sha256) { throw $file }
}
.venv/Scripts/python.exe $scope --level SurveyStation04 --ids way/190710068 --out $pin
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_station.ps1 -Level $level -Baseline
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_station.ps1 -Level $level
.venv/Scripts/python.exe scripts/audit/station_review.py $level
```

Inspect all eleven pairs and the three photographs at
`runs/station/fit/index.html`. The publication step checks the reviewed
input hashes. Reassess any changed evidence or geometry before updating
the decision. Retain the signed-off baseline and use a fresh pin path
on repeat runs.

```powershell
.venv/Scripts/python.exe scripts/audit/station_review.py $level --publish
.venv/Scripts/python.exe $scope --level $level --verify $pin
node scripts/audit/test_station.mjs $level
.venv/Scripts/python.exe -m pytest tests/ocean -q
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level $level -CheckDrive -UpdateShortcut
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/photo_shortcut.ps1 -Level $level
```

The installer verifies 16 files and runs 16 driving checks before
switching the driving shortcut. Previous shortcuts are saved under
`runs/station/$level/Original *.lnk`. Restore them under their original
desktop names to roll back.
