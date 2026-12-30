# Ocean Village frontage review, Pass 4B

The driving shortcut now opens [October afternoon](OCEAN_AUTUMN.md). SurveyFronts01 remains the building review baseline. In SouthamptonMap on UE 5.9 the level is `/Game/CityForge/SurveyFronts01/L_SurveyFronts01`. **Southampton Building Quality** opens the city map. Select an Ocean Village building and follow its comparison link.

[Before and after](../runs/fronts/before-after.png) · [Photograph and both Unreal levels](../runs/fronts/index.html) · [Quality map](../runs/quality/SurveyFronts01/index.html) · [Files and capture hashes](../runs/fronts/SurveyFronts01/verified.json)

## Results on 30 December 2026

| Ocean Village register | [SurveyPhoto05](OCEAN_PHOTO.md) | SurveyFronts01 |
| --- | ---: | ---: |
| Matched visible elevation | 23 | 85 |
| Open with local photo | 93 | 48 |
| Open without local photo | 208 | 191 |
| Total standing buildings | 324 | 324 |

The 239 open buildings remain Recognisable. Two historic plots are outside the register. The browser comparison checked the other 4,654 city records for equality. This review uses the [Pass 4 definition](OCEAN_PHOTO.md) of Photographically Matched. The grade covers the observed elevation. Rear walls, roofs out of sight, interior spaces and present-day occupancy may differ. Sources used to build a façade also informed the judgement.

The [88 decisions](../studies/ocean-village/fronts-review.json) supplement the original review. All 23 prior matches remain, including a new check of 12 Andes Close. Of 19 [adjoining views](../studies/ocean-village/fronts-shared.json), 16 show enough detail for a match. Two replace garden views in the street comparison. The browser identifies the source address. The earlier gallery retains the garden images. A shared photograph alone cannot establish a match.

## Inspection notes

- [Andes and Alcantara](../studies/ocean-village/photo-steps.md) now have staggered gables, arched openings, round lights and paired entrance stairs. The grade covers 19 Andes and 23 Alcantara fronts. The adjoining block beside 54 Alcantara still lacks its round light. Inspect the end of the row at 69 Andes separately.
- [Atlantic and Pacific](../studies/ocean-village/photo-bays.md) gained dormers, coloured bays and balconies. At [11 Atlantic](../runs/fronts/index.html#way/188728656) the balcony next door is too opaque. At 2 Pacific the listing shows the opposite side. Obtain a garden camera before grading.
- [Captains Place](../studies/ocean-village/photo-courts.md) has stepped porches, changed door positions and garage conversions. Check the shallow roof silhouettes at 79–85, the balcony returns at 108–109 and the three entrances around 112 from additional angles.
- [Heritage façades](../studies/ocean-village/photo-heritage.md) include the bow at 1–2 Canute Road, the shops at 3, Wight House and the entrance sequence at Bridge Terrace. The tower lights of Canute Castle still appear too tall. A tree masks the left of Provincial House. Both stay open.

## Build and verify

Start with the [prepared photo study](OCEAN_PHOTO.md), its local reference caches, the saved SurveyPhoto05 map, the Tide03 inventories under `runs/photo/SurveyTide03` and the same street Python and browser environments. Run from the repository root. Use a fresh suffix to rebuild, or recapture the current matching export with the second command.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_photo.ps1 -Level SurveyFronts02
# Alternatively, when the current Saved/Fronts export corresponds to SurveyFronts01
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_photo.ps1 -Level SurveyFronts01 -Recapture
```

The new level starts from Tide03. SurveyPhoto05 supplies comparison images only. The exporter adds 181,966 triangles across ten material meshes covering 165 addresses and substitutes nine mesh copies with 54,982 obsolete faces removed. Those totals are relative to Tide03. The level uses the same driving surface and sky. On import UE reported near-zero tangents or binormals in two inherited meshes. Inspect glass and stone at oblique angles. No new frame-time benchmark was taken.

The runner opens the saved map in a fresh UE process. Both maps use the same 357 poses, including corrected corner and entrance angles. The verifier compares surface assignments, triangle counts, instance inventories, sky, ground and image sizes. [Approval inputs](../studies/ocean-village/fronts-inputs.json) include the ordered retained mesh arrays, additions, address ranges, camera poses and shared references. A change clears approval until visual review. Keep hashes tied to the inspected geometry and evidence.

```powershell
.venv/Scripts/python.exe scripts/audit/photo_review.py SurveyFronts01
node scripts/audit/test_photo.mjs --fronts
.venv/Scripts/python.exe -m pytest tests/ocean -q
```

After reviewing the gallery, install the selected revision. The installer verifies parent packages, checks all 21 transferred files and runs 16 driving tests before switching the driving link. The two shortcut backups are under `runs/fronts/SurveyFronts01`. Restore those links to return to the earlier version. Local package files, photos, screenshots and Unreal caches stay out of Git.

```powershell
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level SurveyFronts01 -UpdateShortcut
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/photo_shortcut.ps1 -Level SurveyFronts01
```
