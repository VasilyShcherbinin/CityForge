# Canute Road and Ocean Village

[Compare 11 Unreal views](../runs/quay/index.html) · [Building audit](../runs/quality/Quay03/index.html#way/96921758) · [Before and after](../runs/quay/before-after.png)

**Drive Southampton** starts on Canute Road. In Unreal, open `/Game/CityForge/Quay03/L_Quay03`. This revision inherits [Empress Heights](EMPRESS_HEIGHTS.md), Union Castle House, the vehicle and all the existing street layers. Original levels, the browser model and the v2 release remain unchanged.

## What changed

* **Pilgrim House, way 96921758.** The [restoration photograph](https://www.pathfinderpersonnel.com/pathfinder-parent-completes-restoration-of-19th-century-southampton-port-building/) and [Stanley Howe's 2010 view](https://commons.wikimedia.org/wiki/File:Pilgrim_House_-_geograph.org.uk_-_1722383.jpg) show two storeys of pale brick, five principal bays, three openings on the west return, a projecting door surround, sash windows and prominent corner masonry. The previous red terrace had three storeys. The new model uses the 3.30 m site datum, a hipped roof reaching 11.10 m above it, a lower eastern bay and a raised side entrance. The rear, small fittings, chimney and interior blinds are estimates. A separate rough slate material reduces the clipped reflection seen in the first two test levels.
* **[Beside the Frog and Frigate](../studies/ocean-village/canute-east.md).** The archived surface survey contains no continuous roof on either of two mapped footprints. A pale enclosure follows the 2018–19 photographs. The yard surface, gate position and panel spacing are inferred. The historical IDs remain searchable. No roof metric or current occupancy is claimed. The existing driving grid still excludes the site.
* **[Harbour Hotel](../studies/ocean-village/harbour-detail.md).** Added glazing divisions, curtains, terrace edges, plant details and jetty furniture. The stepped outline, stair locations and foundation remain those of the released mesh.
* **[Moresby and Hawkins](../studies/ocean-village/tower-detail.md).** Added mullions, vents, balcony fittings, raised seams and roof details on the released planes. The apparent brown core offset in the telephoto basin view remains unresolved. The two tower photo viewpoints are estimates.

## Checks

The complete Quay03 build ran on UE 5.9 on 30 December 2026. The installed SouthamptonMap copy passed all 16 standalone driving checkpoints. Both desktop shortcuts were verified after switching. The Ocean Village test suite passed all 92 tests. Chrome checked all 11 camera pairs, six photographs, the skyline overlay and links back to the audit. The 4,978 records include 4,563 still tagged generic. These counts describe a targeted revision, with substantial work remaining elsewhere.

| Pilgrim House | Empress03 | Quay03 |
| --- | ---: | ---: |
| Median absolute roof difference, 268 shared inset cells | 0.3401 m | 0.2047 m |
| Median absolute difference, 361 full cells | 0.4288 m | 0.2400 m |
| Full cells differing by more than 3 m | 9 | 5 |
| Median skyline discrepancy, 645 columns at 736 px width | 13.98 px | 2.67 px |

These are fits to the modelling evidence. The skyline compares projected triangles with one hand trace at the fitted pose. It does not score the rendered pixels. The two [Pilgrim poses](../studies/ocean-village/pilgrim-poses.json) have control-point RMS residuals of 5.43 and 6.48 px. The [hotel poses](../studies/ocean-village/harbour-poses.json) have residuals of 11.11 and 11.83 px. [Tower cameras](../studies/ocean-village/tower-poses.json) have no fitted residual. Lighting and viewpoints differ from the photographs.

The export removes 731 shell and 7,110 inferred trim triangles, retaining the 54 Pilgrim foundation triangles. Seven edited chunks preserve 497,234 faces. Six new material groups contain 106,560 triangles. A separate Unreal process reopens the level to check the replacements, new triangle counts, vertex colours and slate assignment before capture. The audit keeps the v2 measurements and the Empress evidence. A B or C is a screening grade.

## Reproduce on Windows

Use the [Empress03 prerequisites](EMPRESS_HEIGHTS.md), including the parent level, its saved export manifests, source FBX chunks, the Drive plugin, the pinned v2 GLB and report, and the completed comparison under runs/empress. Use a fresh level name for changed geometry. The two working folders runs/quay and Saved/Quay hold the latest working data. Archive them locally before making another revision. Do not publish cached photographs.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/run_empress.ps1 -Level Quay03 -Fetch
node scripts/audit/test_facade_compare.mjs --quay
.venv/Scripts/python.exe -m pytest tests/ocean -q
$target = "$HOME\Documents\Unreal Projects\SouthamptonMap\SouthamptonMap.uproject"
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/install_empress.ps1 -Project $target -Level Quay03
```

For an existing matching build use `-Recapture` with the run script. Omit `-Fetch` with cached images. Five original photographs are fetched by digest and a sixth comes from the study archive. The browser smoke test uses Chrome and the [local Playwright dependency](BUILDING_QUALITY.md). Install the optional viewer test dependencies with `npm ci --prefix demo` on a clean checkout.

Run the [standalone drive check](UNREAL_DRIVE.md#rebuild) with `/Game/CityForge/Quay03/L_Quay03` and `-log=QuayValidation.log`. This checks handling near the start, not the entire waterfront. After a successful check, repeat installation with `-UpdateShortcut` to back up the two Empress03 desktop shortcuts in runs/quay and switch to Quay03. To roll back, restore those shortcut files under their original names. Existing content with a different hash is left intact.

Map © OpenStreetMap contributors, ODbL. Contains Environment Agency data © Environment Agency copyright and/or database right 2022, OGL v3.0. Image credits and licence links are in the respective studies and camera files.
