# Old Town waterfront and Canal Walk

SurveyOldPort03 follows [SurveyOldTown05](../old-town/README.md). The 22 P cameras
use the parent O numbering, with one camera per parcel. Seven additional views
and a Tudor House control complete the 30 matched camera pairs. The P prefix on
a camera does not denote a grade.

## Evidence and geometry

- [Pier](pier.json) covers the eight waterside parcels and retains Building 5.
  [The pier approach](https://www.geograph.org.uk/photo/396206) shows striped
  bases and solid gables. [The ferry view](https://commons.wikimedia.org/wiki/File:Town_Quay%2C_Southampton.jpg)
  and [gangway](https://www.geograph.org.uk/photo/3013868) show the alternating
  glazing, piles and access brow. The second render used too much blue glass.
  Revision 03 uses smaller lights, more solid ends and a separate road treatment.
  The passenger landing is decorative and static. There is no moving ferry.
  The low inherited driving deck is unchanged. Freeboard, aprons, bus facilities,
  lamps, signs, railings and the external stairs still need detailed checks.
- [Harbour](harbour.json) covers the [former Harbour Board Offices](https://www.geograph.org.uk/photo/6655558)
  and [Buildings 3 and 7](https://www.geograph.org.uk/photo/445694).
  Compare Harbour and P015 for the ribbed cupola and portico. The adjoining club
  and the forecourt, including the signal crossing, are still simplified.
- [Winkle](winkle.json) covers the chapel, the tavern neighbour and Orchard Place.
  Check P024 for the gated arch and Garden for the leaded lights. The
  [listed address](https://historicengland.org.uk/listing/the-list/list-entry/1302185)
  and [view across the green](https://www.geograph.org.uk/photo/1722043)
  identify Bowling Green House as P043. The exporter retires the earlier P025
  overlay only. Its Lower Canal Walk building remains in the map.
- [Canal](canal.json) covers Bond Central, the historic Elias restaurant frontage
  and two rear parcels. The restaurant uses a period sign. The low survey
  returns at P269 conflict with the mapped envelope. The two planning cases do
  not establish the current condition. It stays Suspect.

The generator selects exact triangle multisets, replaces 14 bodies, adds two
frontages and removes the misidentified overlay. There are 173,469 study
triangles before subtracting retired faces. Source v2 files and parent levels
are unchanged. The reopened inventory verifies materials, mesh counts,
lighting and all instances, allowing removal of 15 trees and their paired
foliage on the exposed pier. The driving grid remains byte-identical.
The mesh changes are visual. No new drivable routes are implied.

## Review

[Decisions](review.json) cover all 16 edited buildings. Eleven advance to
Recognisable. Five lack sufficiently specific evidence. Of 283 Old Town IDs,
3 are Photographically Matched, 49 Recognisable, 230 Approximate and 1 Suspect.
Of 4,978 city IDs the corresponding counts are 116, 535, 4,318 and 9.
The other 4,956 records are unchanged.

Roof comparisons trace the exported triangles against inset EA samples at
their original coordinates. The comparator is the v2 mesh. The pictures use
the later SurveyOldTown05 parent. Across the eight pier parcels the median
of per-building median absolute errors falls from 2.99 to 0.91 m. Samples
over 3 m fall from 2,188 to 526 of 4,455. The long P010 offices account for
296 remaining misses. Across all 16 edited buildings, 565 of 6,200 samples
are still over 3 m. Passing the roof check alone cannot establish a grade.

### Offscreen editor performance

UE 5.9.0, RTX 4090, i7-14700K, 1270 x 830 measured viewport at 100 percent.
Each pass sweeps 0.6 degrees either side of the same heading for 180 frames.
173 to 179 frames per run recorded a base pass. Values show parent then revision.
Use these short runs for regression checks only. They do not measure game FPS.

| Camera | Median ms | p95 ms | GPU median ms | Peak local MB |
|---|---|---|---|---|
| P015 | 8.33 / 8.33 | 8.34 / 8.34 | 7.73 / 7.72 | 4466 / 4496 |
| Street | 10.81 / 10.66 | 12.61 / 12.13 | 10.34 / 10.19 | 4502 / 4533 |
| Aerial | 8.33 / 8.33 | 8.34 / 8.34 | 7.25 / 7.18 | 4502 / 4533 |

## Reproduction

Use the prepared Windows checkout described in the parent study. Keep its
survey arrays, Blender Python environment, Saved FBX manifests, v2 GLB,
verified parent packages and local audit. Run from the repository root.
Use a fresh revision name for a new build. Review the images and update the
decisions if changing any geometry. Keep generated outputs local.

```powershell
$level = 'SurveyOldPort03'
$py = '.venv/Scripts/python.exe'
$scope = '.agents/skills/cityforge-improve-area/scripts/scope.py'
& $py $scope --level SurveyOldTown05 --area OldTown --out runs/oldport/baseline.json
& scripts/unreal/run_oldport.ps1 -Level $level -Baseline
& scripts/unreal/run_oldport.ps1 -Level $level
& scripts/unreal/run_oldport.ps1 -Level $level -Profile
& $py scripts/audit/oldport_review.py $level
& $py $scope --level $level --verify runs/oldport/baseline.json
& $py -m pytest tests/ocean -q
```

Open `runs/oldport/index.html` for the paired gallery and source links.
The revision folder contains `old-port.csv`, `verified.json`, `performance.json`
and the full PNGs. The city audit is under `runs/quality/<level>/all-buildings.html`.
Use `-Recapture -Cameras P024_Garden` to refresh only those two views.
If a camera moves, repeat the matching baseline captures too.

On the existing SouthamptonMap installation with its parent chain and desktop
shortcuts, verify the game and switch shortcuts after review.

```powershell
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
& scripts/unreal/install_finish.ps1 -Project $project -Level $level -CheckDrive -UpdateShortcut
& scripts/unreal/photo_shortcut.ps1 -Level $level
```

The Unreal map path is `/Game/CityForge/SurveyOldPort03/L_SurveyOldPort03`.
The driving test covers the existing 16 checks. It does not test the new
passenger brow. Reference photographs are linked only.
