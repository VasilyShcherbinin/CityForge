# Kimber's Tower and the former courts

[Explore SurveyTower02 in Three.js](../../runs/three/SurveyTower02/index.html) · [Materials and Gaussian splats](../../docs/THREE.md#surveytower02)

SurveyPrecinct03 to SurveyTower02, 30 December 2026. [Compare eight cameras](../../runs/tower/index.html) or open [the tower in the city audit](../../runs/quality/SurveyTower02/index.html#way/251430771).

## What the cameras show

The south and level views confirmed that the outer H-shaped plan of way/251430777 continued up to the clocks. The wide straight shaft made the dials look small. Way/251430771 and the additional cap in the earlier Portrait pass belong to the same tower. The replacement follows the [council study of the Civic Centre](https://www.southampton.gov.uk/media/dbllibdg/soton-tallbldg-final-study-copyright-2_tcm63-395432.pdf#page=6) and the photographs below.

- The twin lower returns finish at 29.88 m ODN. The shaft tapers from 7.58 m to about 6.24 m at dial height. The four dials have pale panels and dark hands. Above them sit bronze louvres, stone piers and a shallow copper pyramid. The apex stays at 68.45 m ODN. The tower centre moves from (-1200.014, 1387.86) to (-1200.50, 1390.00), the high return cluster on the pinned survey, within the original footprints. Coordinates are east and north in metres relative to OSGB (442960, 110840).
- Havelock Road showed a blank street wall below the tower. The west side of way/251061517 gains the arched portal, lantern, doors, steps, contrasting courses and paired window rows. The stepped roofs behind it now meet the tower. The retained trees intermittently obscure the Museum camera. Guildhall Square shows only the top of the belfry above the pediment from this position. The oblique skyline view checks the scale against neighbouring buildings.
- The geometry is a fit to period references. The clock time is static. Masonry, dial markers, window divisions, roof junctions and the recessed entrance are estimates. The entrance is closed and the wider complex retains simplified roofs and walls. All three records remain Recognisable.

## Image register

Original files inspected via Wikimedia Commons. The Geograph images are credited under CC BY-SA 2.0. See the linked pages for dates and licence details. Photographs informed the geometry and are excluded from the packages and source tree.

| Reference | Use | SHA-256 |
|---|---|---|
| [Jaggery, Geograph 3765449](https://commons.wikimedia.org/wiki/File:Southampton_Civic_Centre_clock_tower_-_geograph.org.uk_-_3765449.jpg) | Taper, slot rhythm, podium and clock scale | 072bcef012e55b033c0e6b2b9158cdd3a37ffb1079e8260f748961f41e666197 |
| [Stephen McKay, Geograph 4049147](https://commons.wikimedia.org/wiki/File:Southampton_Civic_Centre_Clock_Tower_-_geograph.org.uk_-_4049147.jpg) | Dial bars, hands, louvres and green ledge | 7ed279d5ce8024b9e11763558ab6bf4b967e92f1b2b27a495cf91eb4ca129a0c |
| [Christine Matthews, Geograph 1723324](https://commons.wikimedia.org/wiki/File:Clock_Tower,_Civic_Centre,_Southampton_-_geograph.org.uk_-_1723324.jpg) | Lantern, portal and warm masonry variation | a22900edf2a17a28516ae441d395389c2b6e217c83c102be18fbab1f962a11ac |
| [AlanFord, 7 June 2005, public domain](https://commons.wikimedia.org/wiki/File:Southampton-CivicCentre-West.jpg) | Former courts entrance, taper, lower returns and windows | 399ecab782a714a45b96c58fb23dcfc4c0bca247fbb529b54ad8413114c5ee8a |
| [John Lucas, Geograph 6445477](https://commons.wikimedia.org/wiki/File:Southampton_Civic_Centre_clock_tower_-_geograph.org.uk_-_6445477.jpg) | Skyline from a distance | c6be5b2551983df7e2299d585ad70b5b559f6b0661cb696e20529ec5230283f1 |
| [John Lucas, Geograph 6882430](https://commons.wikimedia.org/wiki/File:Southampton_Civic_Centre,_clock_tower_-_geograph.org.uk_-_6882430.jpg) | Roof pitch and colour | cd1ea4a47bfb1d57b32b8ea670bcc2ed73544751543d89f8bcdd0568b5ac1940 |

## Geometry and checks

The exporter matches all 3,146 above-ground v2 triangles of the two IDs and the 212 Portrait roof triangles by ordered vertex coordinates. The four edited meshes retain unrelated vertices, normals, UVs and colours. Foundations are unchanged. Three new meshes contain 15,812 triangles including the west wing, a net addition of 12,454. Only 144 previously empty half-metre cells at the entrance become obstacles. The underlying terrain and driving lanes are unchanged.

The internal fit check casts vertical rays at cell centres on the original 1 m Environment Agency survey. Across the 10 m square centred on (-1200, 1390), 37 cells measure above 45 m ODN. The parent model puts 90 cells above that height and the revision puts 44 there. Mismatches with that outline fall from 53 cells to nine. On the 37 high cells the median absolute difference falls from 1.19 m to 0.39 m. Thirteen still differ by more than 3 m, particularly at edges. These results are sensitive to sampling and use the same grid as the fit. The older audit metrics describe different insets on the two separate OSM polygons.

## Reproduce

Use the prepared [precinct workspace](precinct.md), its verified parent installed in SouthamptonMap, the matching Centre and Portrait FBX staging files, v2 release, both Python environments and UE 5.9. Use a fresh revision name. The tower staging folder is reused. The review compares the reopened scene to its parent and writes the HTML, inventory and quality audit. The browser test checks all 16 PNGs, audit links and the eight before/after sheets.

```powershell
$level='SurveyTower03'
$project="$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_tower.ps1 -Level $level -Baseline
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_tower.ps1 -Level $level
.venv/Scripts/python.exe scripts/audit/tower_review.py $level
node scripts/audit/test_tower.mjs $level
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level $level -CheckDrive -UpdateShortcut
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/photo_shortcut.ps1 -Level $level
```

The final two commands back up the original desktop shortcuts in the revision directory before switching. The installed SurveyTower02 passed all 16 standard driving checks. The comparison shots are offscreen editor renders.
