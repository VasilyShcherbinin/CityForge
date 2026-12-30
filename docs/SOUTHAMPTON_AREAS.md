# Southampton district environment pass

The [City Centre revision](../studies/city-centre/README.md) supersedes this build for both desktop shortcuts.

The original district build used `/Game/CityForge/SurveyAreas03/L_SurveyAreas03` in SouthamptonMap. Use the [district selector](../runs/areas/index.html) to compare October lighting before and after the street and material work. [All eight comparisons](../runs/areas/before-after.png) and [the verification record](../runs/areas/SurveyAreas03/verified.json) are local build outputs. The earlier drive shortcut is backed up in `runs/areas/SurveyAreas03`. At that point the Building Quality shortcut retained the photographic review baseline.

## District inspection

The districts group the v2 model for production and review. Boundaries follow the local ENU coordinate rules in [area_views.py](../scripts/unreal/area_views.py). They are approximate and have no administrative meaning. The comparison sheets link to matching 1600 × 1000 cameras. Counts describe additions over [SurveyAutumn03](OCEAN_AUTUMN.md).

| Area and paired views | Trees | People | Furniture | Kerb stones | Findings |
| --- | ---: | ---: | ---: | ---: | --- |
| [Terminus, Oxford Street and Queen's Park](../runs/areas/SurveyAreas03/Terminus-pairs.png) | 240 | 219 | 70 | 4,212 | The trees and paving break up the long street walls. The pale shopfronts need more independent entrances and signage. |
| [Old Town and Town Quay](../runs/areas/SurveyAreas03/OldTown-pairs.png) | 282 | 270 | 83 | 4,784 | Tudor House remains visible across the square. Many nearby walls on Bugle Street are flat and the historic details still vary. |
| [City centre and Civic Centre](../runs/areas/SurveyAreas03/Centre-pairs.png) | 353 | 286 | 77 | 6,145 | Above Bar gains a canopy and pedestrians. East Street has long stretches of simplified retail frontage. |
| [Western approaches and station](../runs/areas/SurveyAreas03/West-pairs.png) | 365 | 253 | 89 | 7,665 | Blechynden Terrace and Wyndham Court retain open sightlines. The larger industrial yards still look sparse. |
| [Chapel and bridge approaches](../runs/areas/SurveyAreas03/Chapel-pairs.png) | 158 | 146 | 36 | 1,586 | More planting along Albert Road. Blank commercial walls on Floating Bridge Road remain. |
| [St Mary's, stadium and Northam](../runs/areas/SurveyAreas03/Mary-pairs.png) | 554 | 443 | 162 | 10,962 | The new canopy and window shading read best on St Mary Street. The stadium perimeter remains a broad rail and service corridor. |
| [Woolston and Victoria Road](../runs/areas/SurveyAreas03/Woolston-pairs.png) | 498 | 392 | 107 | 11,381 | Narrow pavements leave fewer planting sites on Victoria Road. The shop and house openings repeat. |
| [Pear Tree and east bank](../runs/areas/SurveyAreas03/PearTree-pairs.png) | 232 | 154 | 43 | 4,656 | The church is visible between trees. The finite map edge remains visible behind it. |

## Technical scope

The street pass adds 2,682 trees, 2,163 static pedestrians, 667 furniture items and 2,668 tree grilles. There are 17,186 new grass, border and shrub groups, including 198 in the rectangular marina review area outside the earlier planting mask. A further 40,000 fallen leaves follow surface triangles. The street geometry includes 51,391 kerb stones, 1,216 drain inserts and 760 utility covers. Planting, furniture, drains and kerbs are illustrative. Their placement uses the existing mapped alignments, terrain and exclusion areas. Traffic remains static.

The project uses the October sky and road shading throughout. Thirty existing mesh actors receive material or glazing changes, including paved ground, the Finish masonry materials and room shading on 112,014 eligible panes. Four replacement glazing meshes preserve original vertices, normal vectors, vertex colours and UV0. Additional UV channels describe each opening for the existing shader. Nine separate streetscape meshes add 1,049,686 triangles. The paving reuses the original path surface at a small height offset. Thin cuts retain their previous surface. The exporter repairs missing split normals from the same triangle. World-space paving does not need the constant white colour channel that Unreal strips.

A fresh editor process reopened each level. The verifier checks 38 matching camera pairs, the original static mesh counts, expected materials, instance counts, original tree transforms, the sky, all 15 local package files and the collision grid. New street objects occupy 17,125 previously empty half-metre cells. Terrain heights, roads, parking and previous obstacles are unchanged. The installed level passed all 16 standard driving checks. They exercise the standard test route. Street cameras sample the other areas. No building quality grades changed.

## Performance

Unreal 5.9, RTX 4090 and i7-14700K. The same 1270 by 830 offscreen editor viewport sampled 180 frames per camera after warm-up. The first unrestricted runs had fewer than 160 rendered frames at two cameras in each build. Both maps were resampled with a benchmark-only limit of 72 FPS. At least 179 samples per camera registered a base pass. Median frame time was 13.89 ms under this limit. Uncapped driving performance remains unmeasured. Peak local GPU memory rose from 4,160 to 4,369 MB.

| Location | October GPU median, ms | Districts GPU median, ms |
| --- | ---: | ---: |
| Terminus Terrace | 4.985 | 5.309 |
| High Street | 4.872 | 4.888 |
| Above Bar Street | 4.517 | 4.842 |
| Blechynden Terrace | 4.622 | 4.749 |
| Albert Road North | 5.022 | 5.761 |
| St Mary Street | 4.743 | 4.936 |
| Victoria Road | 4.863 | 5.108 |
| Peartree Road | 5.022 | 5.672 |
| Aerial | 4.841 | 4.697 |

## Reproduction

Start with the prepared October level and its saved Urban, Realm, SurveyBase, Survey, Empress and Autumn inputs. Keep the local v2 FBXs, OSM geometry, existing Python environments, previous tree readback and Playwright installation. From the repository root, choose a fresh suffix to build a new revision. Use the matching saved export for recapture.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_areas.ps1 -Level SurveyAreas04
# For the installed revision with matching inputs
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_areas.ps1 -Level SurveyAreas03 -Recapture
```

The runner groups work in district order, writes placements and the driving surface under `runs/areas`, exports only the new layers to `unreal/CityForge/Saved/Areas`, creates a new map from SurveyAutumn03, then captures and profiles both versions. The gallery and audit can also be refreshed separately.

```powershell
.venv/Scripts/python.exe scripts/audit/area_review.py SurveyAreas03
node scripts/audit/test_finish.mjs --areas
.venv/Scripts/python.exe -m pytest tests/ocean -q
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level SurveyAreas03 -UpdateShortcut
```

Only source and documentation are tracked. The original imagery, Unreal packages, caches and generated review files remain local.
