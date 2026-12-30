# Ocean Village materials and glazing

**Drive Southampton** now opens [Pass 3](OCEAN_TIDE.md), built on [Pass 2](OCEAN_STREETS.md). Pass 1 remains available at `/Game/CityForge/SurveyFinish03/L_SurveyFinish03` in SouthamptonMap. The [building register](OCEAN_VILLAGE.md) stays on SurveyVillage03. Building grades, vehicle controls and starting location are unchanged.

[Compare 20 camera positions](../runs/finish/index.html) · [Three paired street views](../runs/finish/before-after.png) · [Inspect the verified files](../runs/finish/SurveyFinish03/verified.json)

## Inspect the route

Use the slider or open the full 1600 × 1000 PNGs. Both sides use the same camera, lighting commands and driving shadow settings. The images are Unreal editor captures. Start with the two oblique Canute views to see the room projection change with the viewpoint. Continue to Ocean Way, Admirals Quay, Harbour Hotel and Channel Way, then Atlantic Close and the marina aerial.

- Canute Road has more legible mortar, varied brick faces and window recesses. Sky reflections move across partly furnished window openings. Some panes are still very dark. The small black specks at the masonry camera and stepped shadows beneath frames are visible at driving settings.
- Atlantic Close has more variation behind the tall strips of glass. The garage doors and paving still look uniform. The large window bays can read as several separate rooms.
- Admirals Quay, Channel Way and the hotel show a smaller difference at a distance. The glazing fades to tinted reflective surfaces at shallow angles and long range. The bare quays, repeated boats and plain footways remain visible. At aerial scale the city boundary and changes in ground coverage are conspicuous.
- The finer shadow preview changes the first virtual shadow map clipmap level from 13 to 9. This improves some edges but triggered a non-Nanite marking queue overflow at load. Tests at 11 and 12 also triggered it. Keep 13 in the driving map pending work on shadow caster grouping. The preview is separate from the material comparison.

## Scope and evidence

The build clones SurveyVillage03 and replaces 30 component assignments across the Marina, SurveyVillage, Quay and Union mesh groups. The assignment unit is a mesh group. Some panels extend beyond Ocean Village. No building outline, façade layout, road, tree, water surface or light was moved. No new address-level evidence was collected. Retain the source survey's uncertainties.

The six generated surface sets contain colour, DirectX normal and packed mortar, roughness and occlusion maps at 1024 or 2048 pixels square. UV0 retains the original module spacing. World position controls larger stains and vertex colour retains the underlying tint. Painted and plain surfaces reuse stone grain, slate reuses the tile set. These are procedural interpretations of the finishes.

Four glass FBXs retain the original positions, normals, UV0 and colours, checked by reading both files. Extra UV channels encode local opening coordinates, physical size and stable variation. The exporter selected 25,681 upright rectangular panels, including 25,156 with centres within ±480 m east and ±460 m north of the scene origin. These are panels, not counts of individual windows or homes. Openings must measure at least 0.44 m and under 5.6 m across, and over 1.105 m and under 4.6 m high. Small strips and other ineligible glass retain a simpler tint.

The opaque glass shader traces a view ray through an inferred reveal and a shallow room box. Curtains, roller blinds, pictures and lamps are simulated. These rooms cannot be entered and adjoining panes may disagree. The shader uses Unreal lighting and specular reflections. UE reported degenerate tangent bases on `SM_F_SurveyVillageBase_glass`. The material uses the world normal without a tangent-space normal texture on glass. Inspect this mesh again before adding normal detail to glazing.

## Measured on this PC

Unreal 5.9.0, RTX 4090, Core i7-14700K. Offscreen editor game view measured 1270 × 830 at 100% screen percentage. Each sample pans ±0.6° over 180 frames after warm-up. Another editor session remained open. The first baseline was uneven, with 95th-percentile frame times of 8.34, 31.66, 31.27 and 24.31 ms in table order. The repeat baseline and both revised samples ran sequentially and clustered around 120 Hz. The median frame time was 8.33 ms and the 95th percentile was about 8.34 ms in all repeat samples.

| Camera | Original GPU ms | Revised GPU ms | Finer shadows GPU ms |
|---|---:|---:|---:|
| Canute Road | 4.118 | 4.113 | 4.078 |
| Atlantic Close | 3.895 | 3.896 | 3.881 |
| Admirals Quay | 4.497 | 4.494 | 4.491 |
| Aerial | 3.537 | 3.541 | 3.544 |

Peak reported local GPU memory went from 4,052.7 MB to 4,111.9 MB, or 4,110.0 MB in the shadow preview. The frame pacing limit and the noisy initial run make small timing differences inconclusive. These figures cannot predict full-screen driving or 4K throughput.

The reopened levels agreed on triangle counts across all 99 inventoried static mesh actors. The 30 expected changes persisted and the ground files matched byte for byte. The installer checked 34 files in SouthamptonMap. The standalone game reported Harbour Parade clearance and passed 16 drive checks. Chrome decoded all 60 captures and exercised the comparison controls. All 92 Ocean Village tests passed.

## Rebuild and verify

Start at the repo root with [SurveyVillage03 and its dependencies](OCEAN_VILLAGE.md) already built. Preserve the Saved FBXs and manifests for SurveyVillageBase, SurveyVillage, Quay and Union, plus `runs/village/poses.json`. Use the existing NumPy and Pillow environment in .venv, the Blender Python environment in runs/street-venv, local Chrome and Playwright in runs/v2. The default editor is D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe. Override with `-Editor` if needed.

```powershell
powershell.exe -ExecutionPolicy Bypass -File scripts/unreal/run_finish.ps1 -Level SurveyFinish04
.venv/Scripts/python.exe -m pytest tests/ocean -q
```

Use a fresh revision for any content change. The script generates the maps and glazing, builds the level in the development project, reopens it, captures three image sets, profiles four cameras per configuration and runs the browser check. Use `-Recapture` only with an existing level and matching build inputs. The output under runs/finish is a local working report. Archive that directory and the matching Saved/Finish and Saved/Profiling/CSV files before switching studies if you need the earlier report.

```powershell
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
powershell.exe -ExecutionPolicy Bypass -File scripts/unreal/install_finish.ps1 -Project $project -Level SurveyFinish04 -CheckDrive
```

Review the images first. Use `-UpdateShortcut` to repeat the standalone check, back up the existing drive link and select the new revision. To return to SurveyVillage03, open [the saved SurveyVillage03 shortcut](../runs/finish/SurveyFinish03/Original%20Drive%20Southampton.lnk) or copy it back to the desktop as **Drive Southampton.lnk**. Generated content, FBXs, captures and logs stay local.
