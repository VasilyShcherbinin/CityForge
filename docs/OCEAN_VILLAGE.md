# Ocean Village in SouthamptonMap

[Browse the paired Unreal views](../runs/village/index.html) · [Quality map](../runs/quality/SurveyVillage03/index.html#way/185004148) · [Review CSV](../runs/village/review.csv)

**Drive Southampton** now opens the [water and planting revision](OCEAN_TIDE.md), based on the [street study](OCEAN_STREETS.md) and the [materials and glazing revision](OCEAN_FINISH.md). The earlier map `/Game/CityForge/SurveyVillage03/L_SurveyVillage03` remains the geometry and grading baseline. This map inherits the vehicle, road network and ground grid from [Survey03](SURVEY.md). The survey remains a reconstruction of several dates. For instance, the former play centre behind Canute Road appears in [older aerial photography](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/1049/19/175756/260114) but appears to be gone in [a later edition](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/41468/19/175756/260114). The map preserves the four sawtooth spans supported by the archived survey.

## What B means here

The geographic selection is all 306 original marina records plus 20 adjacent landmark and Terminus Terrace records. Two original Canute Road polygons, ways 185004149 and 185004157, were already cleared in Quay03. Their history and existing C estimates stay in the register under **Ocean Village historic plots**. The **Ocean Village buildings** filter covers 304 marina buildings and 20 approaches. The other 4,652 records retain their Survey03 data.

| Evidence | Count | Interpretation |
|---|---:|---|
| Earlier B | 35 | Existing assessments retained |
| Roof and reference | 265 | Building, terrace, street or development reference with a passing roof screen |
| Aerial reference | 16 | Massing supported by aerial evidence and the survey. Street details are inferred |
| Visual judgement | 8 | Identifiable design despite a failed roof screen. See **Ocean Village roof review** |
| Historical plot | 2 | No current building scored |

These are provisional estimates. A B can be based on a repeated terrace or a recognisable group. It does not establish that a person could identify every address independently. The 78 area cameras include obliques for coverage and close views of selected façades. Some sides are occluded. Choose a footprint, open **Compare Unreal renders**, then switch between the nearest area views. The camera selector also includes all other views. The site label stays fixed as the view changes. The source links and notes distinguish direct observations from extrapolations. Manual reviews in older versions remain in those versions.

## Changes and measurements

The generators add detail at 271 footprints and rebuild 17 more. They remove 13,084 indexed triangles, preserve 466 foundation triangles at the replaced sites and export 526,830 new triangles. The 289th reassessment, 53 Terminus Terrace, already had a street study. The revised roof check resolves the sparse sample there without changing the geometry.

* [Bridge Terrace](../runs/village/index.html#way/185004163) uses four rendered fronts, a brick end, shutters, raised steps and a canopy. [Consulate House](../runs/village/index.html#way/185004148) gains dormers, two dark projecting bays and three door portals. [Bank House](../runs/village/index.html#way/184359508) and [Wilts and Dorset Bank](../runs/village/index.html#way/184359514) are different buildings.
* [4 and 5 Canute Road](../runs/village/index.html#way/368699160) have independent low rear returns, shopfronts, sashes and a dentil course. [The Marsh](../runs/village/index.html#way/185004145) and the [Canute Castle Hotel](../runs/village/index.html#way/184354994) gain individual corner elevations.
* District details include garage doors, stair piers, window trim, brick and render panels, roller shades, rooflights, balcony returns, glazed guards, office entrances and shop canopies. Exact ornament, lettering, interiors, many rear walls and changing tenants remain approximate.

The roof test uses vertical rays against the indexed v2 triangles plus the new layer, or just the replacement where applicable. It excludes separately generated scenery, earlier additive detail and neighbouring footprints. The height raster is relative to ground. The Royal Albert Hotel is subtracted from the enclosing block as in the district generator. The main screen requires at least eight hits, 90% coverage, median absolute difference at most 2 m and at most a quarter of hits over 3 m. Five narrow footprints originally had seven hits. All five pass both a 0.35 m inset and the full footprint. The audit retains the release figures beside the new check. See [all measurements](../runs/village/roofs.json) for a repeat on identical cells. Sampling and float precision can differ from the released table.

| Site | Original median, m | Revised median, m | Hits over 3 m before and after |
|---|---:|---:|---:|
| 4 Canute Road | 1.55 | 0.34 | 14 → 0 |
| 5 Canute Road | 0.98 | 0.33 | 9 → 1 |
| Albert Road workshop 185004152 | 0.43 | 0.38 | 18 → 1 |
| Captains Place garage | 0.90 | 0.32 | 0 → 0 |
| Floating Bridge garages | 1.85 | 0.13 | 0 → 2 |
| Former play centre | 0.79 | 0.25 | 0 → 0 |
| Bank House | 0.31 | 1.44 | 0 → 0 |
| 6–9 Canute Road | 0.23 | 0.35 | 15 → 47 |

The last two still pass but need closer roof work. Bank House has a simplified cap. The additional rear storey transition at 6–9 is estimated. Captains Place has only a partial aerial view and the garage door side is uncertain. Atlantic Mansions retains survey height despite fewer floors in an older picture.

The eight exception records retain their roof warnings. Moresby, Hawkins and the hotel have complex stepped roof and podium outlines. Moorhead Court's wings are high and Sapphire Court has inconsistent edge returns. Two small glazed premises under the towers overlap much higher returns. Endeavour Court exceeds the quarter threshold on repeat measurement with 207 of 809 hits. Each judgement is recorded separately in the review. These grades concern recognition. They do not certify the elevations or resolve the conflicts.

## Verification on this PC

UE 5.9 saved and reopened SurveyVillage03. The persistence check found the expected replacement mesh names, triangle counts and vertex colours. The installer verified 21 local files in SouthamptonMap. The standalone drive ran with `-CFDriveCheck -RenderOffscreen`, recorded Harbour Parade clearance and passed all 16 checks. The quality shortcut still targets this revision. Both original Survey03 shortcut backups are in runs/village.

All 92 Ocean Village tests passed. The Chrome test exercised all 326 selections, decoded all 78 pairs, checked the quality map and confirmed that the 4,652 records outside the selection were unchanged. This tests navigation and data integrity. Some of the 134 terrace assessments share a group reference, and the local images do not cover every facade at street level. No new frame-time benchmark was taken.

## Reproduce

Start at the repository root with the pinned v2 GLB, the earlier Survey03 content, its Saved manifests, its register and the Python and Unreal environments described in [Survey](SURVEY.md). Keep the Quay camera poses for the four waterfront repeats. Use a fresh level name for another build. The script refuses to replace an existing level.

```powershell
powershell.exe -ExecutionPolicy Bypass -File scripts/unreal/run_empress.ps1 -Level SurveyVillage04
node scripts/audit/test_village.mjs
```

Use `-Recapture` with a matching existing level and its original Saved manifests to repeat the measurements and captures. The browser test uses local Chrome and the existing Playwright installation under runs/v2. It checks the registers, links and image pairs and produces [streets](../runs/village/streets.png), [corners](../runs/village/corners.png), [marina](../runs/village/marina.png) and [yards](../runs/village/yards.png). Review those and the remaining views before switching a driving shortcut.

```powershell
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell.exe -ExecutionPolicy Bypass -File scripts/unreal/install_empress.ps1 -Level SurveyVillage04 -Project $project
```

The installer checks the Survey03 parent, drive plugin, manifests and image hashes. The optional `-UpdateShortcut` step expects shortcuts still pointing at Survey03 and backs them up in runs/village. For a revised level, open the new map directly if already using a Village shortcut. The local project, generated meshes, browser output and photo files are excluded from version control. Only the generators, evidence notes and checks belong in source.
