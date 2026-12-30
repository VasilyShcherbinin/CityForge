# October afternoon in Southampton

**Drive Southampton** now opens the [district build](SOUTHAMPTON_AREAS.md). To view the earlier October experiment in SouthamptonMap, open `/Game/CityForge/SurveyAutumn03/L_SurveyAutumn03`. [SurveyFronts01](OCEAN_FRONTS.md) remains the baseline for the Building Quality shortcut. This lighting experiment leaves architectural grades unchanged.

[Compare 27 cameras](../runs/autumn/index.html) · [Before and after](../runs/autumn/before-after.png) · [Driving view](../runs/autumn/SurveyAutumn03/DriveStart.png) · [Verification record](../runs/autumn/SurveyAutumn03/verified.json)

## Art direction

The five local New York references in `examplescreen` show sunlit autumn crowns, clear blue openings in the cloud, textured roads, worn markings and readable shadow detail. They informed the look only. The reference images are outside version control. No imagery is projected onto Southampton.

The final level uses a south-west sun at 26 degrees elevation, 54,000 lux and 5650 K with a 0.86 degree source. The sky light captures in real time. Adjusted atmospheric scattering, cloud height, height fog and sky colour separate the skyline from the nearer buildings. The camera uses a fixed EV100 of 12.48 with restrained bloom, cooler shade and reduced motion blur. The light and colours describe an illustrative afternoon rather than a measured historical condition.

- Original tree locations are unchanged. The paired trunk and canopy transforms vary in height and width. Green, ochre, amber and copper pigments use per-instance variation, branch position and original vertex tones.
- Additional street trees are illustrative. There are 60 on Ocean Way, 39 on Canute Road, 24 on Channel Way and six on Albert Road South. The placement script checks mapped lanes, paths, walls, street lamps, nearby trees and camera positions. A clear view of the rounded corner at 1–2 Canute Road was restored after the second trial. Some upper branches can overlap street furniture and façades from certain angles.
- The [16,000 fallen leaves](../studies/ocean-village/autumn-litter.md) are static folded geometry in a single non-colliding mesh. Their distribution is local to the marina study. The canopy shader applies citywide.
- Dry asphalt and eroded road paint reuse the existing Realm maps. Repair edges, colour changes and roughness are procedural. The six reassigned road meshes retain their geometry and British markings.
- Open differences from the references include static pedestrians and parked vehicles, limited shop window interiors, repeated street furniture and less complex clouds. The aerial view exposes the finite reconstruction boundary.

## Verification and timing

A separate offscreen UE 5.9 process reopened each level. All 27 pairs use the same 1600 × 1000 cameras. Every parent static mesh retained its name and triangle count. All 7,253 parent tree locations persisted. The ground verification detected 475 formerly empty half-metre cells changed to solid at the additional trunks. All road, parking, pre-existing obstacle cells and elevation samples were preserved. The installer checked six files and passed the 16 standalone driving checks.

On the local RTX 4090, the profiler sampled 180 frames after warm-up in each 1270 × 830 editor view. Median frame time stayed near 8.33 ms, consistent with a 120 Hz limit. The values below measure GPU time in milliseconds. Small differences can be run-to-run variation. Peak local GPU memory reported by the profiler moved from 4,211 to 4,218 MB. These are editor measurements at fixed viewpoints.

| View | Fronts01 | Autumn03 |
| --- | ---: | ---: |
| Canute Road | 4.846 | 4.915 |
| Atlantic Close | 4.491 | 4.572 |
| Admirals Quay | 5.357 | 5.261 |
| Aerial | 4.348 | 4.352 |

## Reproduce

Start with the prepared [Fronts01 project](OCEAN_FRONTS.md), including the Urban and StreetInputs layouts, v2 data, Realm street mesh and placement files, Tide poses, Python environments and Playwright setup. From the repository root, choose a new revision name. The script generates camera poses, planting and driving cells, exports the ground leaves and saves a separate UE level. It then reopens both maps, captures views, samples performance and tests the local review page.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/run_autumn.ps1 -Level SurveyAutumn04
```

Use `-Recapture` with an existing revision only when the matching export and layout are still available. Review the images before switching the desktop shortcut. To verify and install the current revision, run the following.

```powershell
.venv/Scripts/python.exe scripts/audit/autumn_review.py SurveyAutumn03
node scripts/audit/test_finish.mjs --autumn
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level SurveyAutumn03 -UpdateShortcut
```

The installer keeps the previous drive shortcut under `runs/autumn/SurveyAutumn03/Original Drive Southampton.lnk`. Launch it for the original lighting. Standalone drive checks save their own images under the target project's `Saved/Screenshots` folder. The inspected driving images were copied to the local revision folder. The editor's currently open map is left alone.
