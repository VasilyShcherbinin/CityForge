# Southampton Central Police Station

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

## Replay

Start at the repository root on the prepared Windows UE 5.9 workspace.
Keep the v2 report and GLB, staged Survey, Centre and Precinct exports,
previous levels, tower audit, existing Python environments and local
Playwright installation. Use a fresh suffix if the map already exists.


```powershell
$level = "SurveyStation04"
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
$pin = "runs/station/baseline.json"
$select = ".agents/skills/cityforge-improve-area/scripts/scope.py"
.venv/Scripts/python.exe $select --level SurveyTower02 --ids way/190710068 --out $pin
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_station.ps1 -Level $level -Baseline
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_station.ps1 -Level $level
```

Review the eight pairs of PNGs in `runs/station/SurveyTower02` and
`runs/station/$level` before applying the grade. Run the review while
`Saved/Station` still contains this export. The review checks source
hashes, mesh counts, materials, the unchanged ground, instances, sky and
trees, the new apron, reopened actors and paired captures.

```powershell
.venv/Scripts/python.exe scripts/audit/station_review.py $level
.venv/Scripts/python.exe $select --level $level --verify $pin
node scripts/audit/test_station.mjs $level
.venv/Scripts/python.exe -m pytest tests/ocean -q
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level $level -CheckDrive -UpdateShortcut
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/photo_shortcut.ps1 -Level $level
```

Open `runs/station/index.html` for the comparisons or the Building Quality
shortcut for the full register. The installer checks the parent chain and
15 new files before running the 16 driving checks. The previous shortcuts
are backed up under `runs/station/$level/Original *.lnk`. To roll back,
restore those two shortcuts under their original desktop names. The
previous map remains installed.
