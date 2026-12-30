# CityForge · Southampton to Unreal

[Download the full Unreal project](https://github.com/VasilyShcherbinin/CityForge/releases/download/southampton-ue-v2/Southampton-UE.zip) · [Offline viewer](https://github.com/VasilyShcherbinin/CityForge/releases/download/southampton-ue-v2/Southampton-Viewer.zip)

## Southampton street repairs · v2

The full project adds View_Tudor, View_Victoria and View_PearTree. Inspect shop thresholds and the church silhouette. The smaller marina package excludes these locations. The 78 adjusted façades retain the building datum. Steep slopes still need visual checks.

## Terminus Terrace and Portcullis · v2

Use the v2 archive for these revisions. The original GitHub v1 download does not include them. Both v2 projects have View_Terminus and View_SouthWestern. Use the full city for the surrounding streets. Check the eight glazed arches opposite the brick terrace, then the curved South Western House corner. Existing maps are unchanged. Import into a fresh folder using the command below.

### Platform Road

This archive supersedes the v1 model for Platform Road. The v1 download contains the earlier brick building. Use this extracted Southampton-UE project directly, or copy its Data folder to a fresh project. Run `import cityforge_import as cf; cf.build(full=True, name="PortcullisCheck")` in the Python console. The small Marina trial excludes this building. Pilot View_Portcullis to check the three glazed rows and screened base. Use the matching v2 source for regeneration.

## First run on Windows

Use the [release downloads](https://github.com/VasilyShcherbinin/CityForge/releases/tag/southampton-ue-v2). The automatic GitHub source ZIP omits the generated Data folder. Each UE archive contains the project, Python importer, meshes and textures. No Blender, compiler or separate Python installation is needed for the editor path.

| Download | Contents | Command after opening |
|---|---|---|
| OceanVillage-UE.zip | 377 building targets, 20 meshes, 987,568 triangles | `import cityforge_import as cf; cf.build()` |
| Southampton-UE.zip | 4,978 building IDs, 49 meshes, 4,284,898 triangles | `import cityforge_import as cf; cf.build(full=True)` |
| Southampton-GLB.zip | Terrain model and per-building report for Blender or inspection | Import model.glb as glTF 2.0 |

The full archive also supports the small build. Start with the small command in that project if you want to keep both levels together. The full command creates a separate level that already includes the marina.

1. Download one archive and SHA256SUMS.txt into the same directory. In PowerShell run `Get-FileHash .\OceanVillage-UE.zip -Algorithm SHA256` using the chosen filename. Compare with the matching line in `Get-Content .\SHA256SUMS.txt`. Extract all files to a new short writable path such as `C:\CF\Trial`. Keep Data beside CityForge.uproject.
2. Open CityForge.uproject with Unreal Editor. The content-only project leaves the engine version open. The target is UE 5.6 with Python Editor Script Plugin and Editor Scripting Utilities enabled. Restart if prompted. Use a copy for other engine versions. Wait for startup and shader compilation. An empty initial viewport is expected. Save any open work.
3. Open **Window → Output Log** and choose **Python** in its input dropdown. Paste the command from the table as a single line. In Cmd mode prefix the command with `py `. The import runs synchronously and can take time. Watch the Output Log for errors and the final CityForge complete message.
4. Save All. Reopen **Content → CityForge → Marina → L_Marina** or **Southampton → L_Southampton** under CityForge. In the Outliner right-click View_Marina and choose Pilot. Try View_Hotel and View_Basin. The full build adds View_StMarys and View_Centre. Use the editor fly camera. There is no gameplay pawn, navigation or collision pass.

## Sign-off on the PC

The Mac build passed the source tests and offline browser checks. Both terrain builds produced identical model bytes. Raw FBX checks covered triangle indices, colour means, UV indices, bounds and units. The Windows integration branch has now run both imports, saved and reopened all three reviewed levels in UE 5.9.0, and captured the named views. See the [visual and performance report](UNREAL_REPORT.md), [Windows replay](UNREAL_REPLAY.md) and [landmark evidence guide](UNREAL_EVIDENCE.md). The release ZIP still contains the original version.

- Check the log for import failures. Confirm 20 or 49 CF_ mesh actors at world origin and six or seven texture maps respectively. Count the imported triangles in the Static Mesh Editor if a layer disappears. UE may remove degenerates. Record any discrepancy before accepting.
- Compare View_Marina with the marina view in the local [browser demo](https://github.com/VasilyShcherbinin/CityForge/tree/main/demo/ocean-village). The river is east, the hotel sits on the water and the tower rises on the western quay. Check for detached roofs, water clipping and mirrored geography. The pilot includes continuous water and cuts surrounding land at its limits.
- Inspect a wall in Lit and Unlit modes. Check for vertex colour, repeated masonry, coherent scale and opaque reflective glazing. Verify 10 standard brick courses span roughly 75 cm. Inspect roads and shadows at street height. Check for missing material slots, default checkerboards and shader errors.
- In the full city compare The Joiners and Central Hall with the photo tour. Inspect the recessed windows and projecting sills at 106 Bernard Street (OSM way 235654697) and the stepped frontage at 85 Bridge Road (759985777). Check Solent Sky against the museum evidence. A matched camera and source date matter more than a plausible roof colour.
- Restart, open the saved map, repeat both a wide and close view. Capture screenshots, engine version, GPU, resolution, import duration, shader errors and frame time with `stat unit`. Keep the log from Saved/Logs. Record the release tag, view and OSM ID in feedback. Redact local paths before posting logs publicly.

## Troubleshooting

- For a missing module, confirm the project root contains Content/Python/cityforge_import.py. Restart with both plugins enabled. Run `import cityforge_import as cf; cf.check()` to verify files before opening a level. Use `cf.check(full=True)` for the full archive.
- On a checksum error extract a fresh matching archive. To retry an interrupted import use `cf.build(name="Marina02")` or `cf.build(full=True, name="City02")`. Existing destination folders are protected. A failed run can leave partial assets. Keep hand edits outside generated folders.
- A bounds error stops placement if an axis or scale differs by more than 2 cm. Check DefaultEngine.ini and restart. The project requests the legacy [FBX importer](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/FbxStaticMeshImportData?application_version=5.6) via Interchange.FeatureFlags.Import.FBX=False. Do not correct individual actors by eye. Source coordinates are metres east, north, up relative to British National Grid E442960 N110840. Raw FBX stores centimetres. Unreal expects X east, Y south and Z up after handedness conversion. Convert a local point (e,n,h) to (100e,−100n,100h). The browser uses (e,h,−n).
- If geometry looks grey inspect a mesh's vertex colours, UV0 and slot 0. The [material graphs](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialEditingLibrary?application_version=5.6) multiply vertex colour by generated tiling maps where available and set roughness by role. If the viewport is dark wait for shaders, check exposure, atmosphere and sky capture. Use the small import at lower scalability for memory pressure. Distance fields and Lumen are requested in project settings.
- The GLB fallback preserves vertex colours and building face ranges in report.json. The Unreal meshes are regrouped by region and finish. GLB face indices do not identify triangles in the FBX chunks.

## Continue development from source

Clone the [repository](https://github.com/VasilyShcherbinin/CityForge) for source changes. For an exact baseline use the release tag. You can copy just the extracted Data directory to unreal/CityForge/ in that checkout. To regenerate instead, use PowerShell from the repository root with Git, uv, Node/npm and Blender on PATH. The reference build used Python 3.12, Blender 5.3.1 and Node 26.5.0 on macOS. Windows rebuilds are pending verification.

```powershell
git clone https://github.com/VasilyShcherbinin/CityForge.git
cd CityForge
git switch -c unreal-first-run southampton-ue-v2
uv sync --locked --python 3.12
npm ci --prefix trial --ignore-scripts
npm ci --prefix demo --ignore-scripts
$python = ".\.venv\Scripts\python.exe"
& $python -m pytest -q
& $python -m cityforge.ocean --out runs/marina
& $python -m cityforge.ocean.itchen runs/marina --out runs/city --save-comparison
& $python scripts/unreal/terrain_check.py runs/city
& $python studies/ocean-village/audit.py runs/city
node demo/ocean-village/bundle.mjs runs/city
$data = "unreal/CityForge/Data"
blender -b --factory-startup --offline-mode --python-exit-code 1 --python scripts/unreal/export.py -- runs/city $data
blender -b --factory-startup --offline-mode --python-exit-code 1 --python scripts/unreal/verify.py -- $data
& $python scripts/unreal/textures.py $data
& $python unreal/CityForge/Content/Python/cityforge_import.py --check --full
& $python scripts/unreal/package.py runs/city $data runs/release
```

Stop on the first failed command. Use fresh output directories. The terrain GLB SHA-256 is `3a28ec39b4096795c4d3469f0e3c01ca8d326fe71f323958e55da01eee8199ea`. FBX and ZIP metadata can change across exports. Compare the geometric checks and manifests. Browser comparisons are pinned to their source model. Follow the [photo replay procedure](https://github.com/VasilyShcherbinin/CityForge/blob/main/studies/ocean-village/photos/facade-review.md) when geometry changes.

Commit importer, configuration, generator and documentation changes on the working branch. Data, generated Content/CityForge, Saved and caches are ignored. Back up bespoke editor work separately before changing builds. Agree on binary storage before adding .uasset and .umap files. The next priorities after import sign-off are exposure and colour calibration, normal and roughness maps, water and glazing shaders, then spatial chunking and collision after profiling.

## Evidence and limits

This is an interpreted reconstruction. The 377 pilot targets use a rectangular cut around the marina, distinct from the original 306-building study. The full city contains many inferred details. The original review covers 61 photo-guided revisions. Portcullis and Terminus Terrace are subsequent studies. The 96 comparisons include repeated subjects and earlier revisions. Recess depths, material modules, illustrative boats and most window patterns are estimates. The importer uses opaque two-sided materials. Browser and Cycles shading differ. No Street View imagery is distributed.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Elevation © Environment Agency 2022 under the [Open Government Licence v3](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). See the [source study](https://github.com/VasilyShcherbinin/CityForge/tree/main/studies/ocean-village) for elevation provenance, methods, photo credits and individual licences. Retain attribution with redistributed work.
