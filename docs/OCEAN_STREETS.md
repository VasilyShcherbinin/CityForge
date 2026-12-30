# Ocean Village streets and waterfront

**Drive Southampton** now opens [Pass 3](OCEAN_TIDE.md). Pass 2 remains available at `/Game/CityForge/SurveyRealm03/L_SurveyRealm03` in SouthamptonMap. The driving route starts on Canute Road. Head east towards the Ocean Way junction and turn right to approach the marina. Use the comparison viewer for pedestrian-only quays.

[Compare 22 Unreal views](../runs/realm/index.html) · [Three street comparisons](../runs/realm/before-after.png) · [Placements and source IDs](../runs/realm/placements.json) · [Verified packages](../runs/realm/SurveyRealm03/verified.json)

## Scope

Pass 2 inherits [SurveyFinish03](OCEAN_FINISH.md), its lighting, the car, building materials and geographic alignment. The [building register](OCEAN_VILLAGE.md) stays on the same geometry revision. No grades changed. The surface assignments apply to the existing Marina asphalt and land meshes, so they extend beyond the five named streets. Some nearby parking lots also extend outside the original study.

| Added elements | Count |
|---|---:|
| Parked cars in existing bays | 124 |
| Pedestrians | 178 |
| Trees with iron grilles | 54 |
| Planted containers | 62 |
| Benches, bollards, bins and cycle hoops | 15, 60, 34, 25 |
| Road and quay lamps | 19, 3 |
| **Total placed objects** | **574** |
| Individual kerb stones | 3,991 |
| Drainage grilles and access covers | 186, 50 |
| Illustrative give-way markings | 4 approaches |

The road overlay follows mapped centrelines on Canute Road, Ocean Way, Channel Way, Atlantic Close and Pacific Close. The road model assumes 3.55 m either side of the centreline. Kerbs taper at breaks, leaving gaps at junctions. There are no new traffic rules or signals. Vehicle and pedestrian placements are static, with the player car still drivable. All new meshes and texture maps are generated locally.

### Evidence and limitations

Use the [study mapping and attribution](../studies/ocean-village/osm/README.md) for the OpenStreetMap contributors' extract and the [terrain notes](../studies/ocean-village/elevation/README.md) for Environment Agency heights. Coordinates are metres east and north of OSGB (442960, 110840), with ODN heights. Local Canute reference images from the earlier study, including 1 and 2 Canute Road, 3 Canute Road and con1.jpg, show comparatively dry tarmac, uneven wear, kerb edges and sparse signs. They were visual checks only. No imagery was applied to the assets. The road markings, planting, furniture, occupancy and finishes are estimates. The placement ledger associates each object with a road, parking or pedestrian feature. Its IDs describe the context, not surveyed objects.

- **Canute Road** shows less mirror-like asphalt and more legible kerbs and paving. Some inherited yellow lines end abruptly and stone joints can disappear in shadow. Paving uses a consistent world projection that does not turn with every kerb.
- **Ocean Way** now shows parked cars and a clearer footway. Parking uses the earlier row solver and an occupancy check against the driving grid. Car shapes and paint colours repeat. The occupants and parking density have no survey date.
- **Admirals Quay** has seats facing the water, planted boxes, bins and lamps. The lamp heads are daytime fittings without new light sources. Alexandra Quay still has an unexpectedly steep crossfall. The added seating avoids that stretch.
- **Channel Way and the closes** remain sparse along narrow footways and near garage entrances. Far views still expose simplified massing, blank end walls and repeated boats. People have limited detail at close range.
- Existing Paths and Promenade faces were identified by height and colour on the two active stone meshes. A separate textured sheet covers 9,677 of 9,907 candidate triangles. Very thin fragments retain the original finish beneath. The final build avoided the import warnings seen on the first overlay. Two sets of 2048² colour, tangent normal and packed roughness/occlusion textures repeat every 4.8 metres.

### Checks on this machine

Reopening the new map verified 101 static mesh entries including both overlays, plus 61 instanced components. All 99 previous static mesh names and triangle counts persisted. Placement footprints changed 9,291 half-metre cells from open land or parking to solid. All road cells, existing solids and the 259 × 431 height samples matched the parent. The collision model approximates footprints and uses the existing single-height terrain. Kerbs and gratings are visual features. A separate generation produced identical placement, terrain and road arrays.

The installer verified 28 files in SouthamptonMap. Standalone `-CFDriveCheck` reported Harbour Parade clearance and passed 16 checks. That scripted run does not drive every street. All 92 Ocean Village tests passed. Chrome decoded 44 paired-study images and exercised the slider and navigation. Review the captures at full resolution for remaining defects.

### Performance

On an RTX 4090 and i7-14700K, UE 5.9.0 reported a 1270 × 830 offscreen editor viewport at 100% screen percentage. Each run sampled 180 frames per position with a ±0.6° yaw sweep. Another editor was open. The original comparison was also checked in Chrome during the new run, so small timing differences may reflect background load.

| Camera | Pass 1 GPU median ms | Pass 2 GPU median ms | Pass 2 frame p95 ms |
|---|---:|---:|---:|
| Canute Road | 4.101 | 4.264 | 8.347 |
| Atlantic Close | 3.885 | 3.913 | 8.348 |
| Admirals Quay | 4.505 | 4.642 | 8.340 |
| Aerial | 3.538 | 3.582 | 8.340 |

Peak local GPU memory rose from 4,046.4 to 4,115.6 MB. Both passes stayed near 8.33 ms median frame time at the observed pacing limit. These are warmed editor samples. No full-screen or sustained driving frame rate is implied.

## Reproduce

Use the [Pass 1 prerequisites](OCEAN_FINISH.md), including the earlier SurveyVillageBase FBXs, the Urban, Parking and StreetInputs data, and the built SurveyFinish03 level. Run from the repository root. The default editor is D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe. Use a new name for each build.

```powershell
powershell.exe -ExecutionPolicy Bypass -File scripts/unreal/run_realm.ps1 -Level SurveyRealm04
.venv/Scripts/python.exe -m pytest tests/ocean -q
```

The wrapper generates cameras, bakes maps, computes placements, exports with bpy, creates and reopens the level, renders both maps, runs the profiles and builds the review. To repeat captures with unchanged source inputs, use `-Recapture` and the matching level name. Archive runs/realm, Saved/Realm and Saved/Profiling/CSV first to preserve an earlier study. Refresh only the report for the current local build with the following commands.

```powershell
.venv/Scripts/python.exe scripts/audit/realm_review.py SurveyRealm03
node scripts/audit/test_finish.mjs --realm
```

After inspecting a new revision, verify the separate installation.

```powershell
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell.exe -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level SurveyRealm04 -CheckDrive
```

Use `-UpdateShortcut` to verify the drive and switch the link. The [saved Pass 1 shortcut](../runs/realm/SurveyRealm03/Original%20Drive%20Southampton.lnk) opens the previous map. Copy it back to the desktop as **Drive Southampton.lnk** to return to Pass 1. Generated editor packages, local photographs, renders, profiles and caches stay outside Git.
