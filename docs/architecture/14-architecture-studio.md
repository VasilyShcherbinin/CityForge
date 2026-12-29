# Editable Southampton architecture

[Open the offline editor](../../demo/architecture/index.html) · [Bargate fit](../../demo/architecture/bargate.json) · [Church fit](../../demo/architecture/st_marys.json)

The two studies use site-specific templates. A fitter estimates dimensions from mapped outlines and the original 1 m height samples behind the [drafts](13-reconstruction.md). It does not infer the template or façade layout from an arbitrary mesh. Both original drafts and the earlier 61 m church study remain separate.

## Inspect and edit

Use **Architecture** and **LiDAR draft** to compare representations in a shared local frame. Choose **North towers** to see the gatehouse drums, or **Passage** for a view through the central arch. On the church, try **East windows** and **South door**. The component menu isolates named meshes.

![Bargate from the north](../../demo/architecture/north.png)

Each building has three sliders in metres. Shared anchor planes move related trim with the structure. For example, widening the opening also changes the spacing of the neighbouring gates. These are bounded geometric edits. No structural or clearance guarantee follows. **Reset** restores the starting dimensions of the current building. **Save controls** records the site, version, observation digest and three values. **Load** reopens the file. **Export GLB** always saves the entire architectural study, even when inspecting one group or viewing the draft.

## What is measured

- [Fitting](../../src/cityforge/architecture/fit.py) uses the raw height column only. Two local affine calibrations reproduce the reviewed OSTN15 outline vertices. The fitter rejects changed outline hashes and mismatched sample bytes. Local X follows the church nave or gate frontage and local Y points to the left of X. GLB coordinates are X, height above local terrain, minus Y.
- For St Mary’s the nave ridge comes from 11 strip maxima, eaves from a robust slope fit and aisle level from a median. The fitted ridge is 19.06 m. The 35.52 m tower shoulder is especially uncertain. Its 17 samples span 23.56–42.14 m between the 10th and 90th percentiles. The highest supported cell gives the 53.28 m starting finial. A narrow apex may be missed. Setting 61 m tests the earlier height assumption without restoring all the other original proportions.
- The church reuses the earlier authored component layout. The [photo scan](../../src/cityforge/architecture/photo.py) measures three dark vertical runs in a manually chosen region of the [south-east photograph](https://commons.wikimedia.org/wiki/File:St_Mary%27s_Southampton.jpg). Median luminance identifies the glazing between rows 510 and 625 in a 980 × 837 reference frame. Vertical scans estimate top and bottom edges. The [saved measurements](../../studies/st-marys/east-lancets.json) yield a mean centre spacing of 18.45% of the estimated projected wall width. A hand-marked eaves line and symmetry assumption give approximate height ratios. Perspective, reveals and the lack of camera calibration limit these estimates. The [tower doorway](https://commons.wikimedia.org/wiki/File:St_Mary%27s_Southampton_tower_door.jpg) is documented with the other [church references](../../studies/st-marys/README.md). The twin doors, pier, small circular openings and ironwork were interpreted manually.
- Bargate uses the interior median for the main wall level and the 98th percentile for the high parapet. The fitted 12.08 m height is below the 13.32 m raw peak. Its [photo study](../../studies/second-site/facades.md) explains the central passage, blocked posterns, turret placement and decoration. The 3.6 × 4.6 m opening is an estimate.

![Interpreted tower door](../../demo/architecture/south.png)

## Verification and limits

| Building | Groups | Triangles | Grid cells | Mean absolute height difference | 90th percentile |
|---|---:|---:|---:|---:|---:|
| St Mary’s | 11 | 176,626 | 1,105 | 2.26 m | 3.80 m |
| Bargate | 7 | 43,052 | 215 | 2.27 m | 10.41 m |

The comparison casts vertical rays through the final reloaded GLB at the original sample centres. It retains the highest hit, including trim, and assigns zero to misses. Each site has one miss. These are in-sample differences. The earlier draft scores use held-out predictions and cannot establish a ranking against this table. Bargate’s high edge errors and possible horizontal offset still require independent control. The church has applied windows and overlapping masses. Only the gatehouse core is tested as a closed solid with a through passage.

Both default GLBs passed Khronos validation without errors or warnings. Chromium exercised switching, camera presets, component isolation, editing, save, reload and GLB download. Changing the gate width to 4.5 m and the church finial to 63 m produced valid exports with all groups present. Vertex coordinates agreed with command-line builds using the downloaded controls within 0.000004 m. That tolerance describes software agreement only.

## Reproduce

Use the [project setup](../../README.md) and a fresh output directory. The pinned study inputs are already in the checkout. No network, geospatial installation or photograph download is needed for the editor.

```sh
.venv/bin/cityforge architecture --site bargate --out runs/studio
.venv/bin/cityforge architecture --site st_marys --out runs/studio
node demo/architecture/bundle.mjs runs/studio
.venv/bin/pytest -q tests/architecture
```

To replay an edit, substitute the path of the downloaded control file.

```sh
.venv/bin/cityforge architecture --site bargate --controls ~/Downloads/bargate-architecture.json --out runs/variation
```

Each output directory contains model.glb, controls.json and report.json. The gallery builder expects unedited starting values. To repeat the optional image measurement with the original pinned JPEG, run the following comparison.

```sh
.venv/bin/python -m cityforge.architecture.photo runs/church.jpg | diff - studies/st-marys/east-lancets.json
```

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Contains Environment Agency data © Environment Agency copyright and/or database right 2022, [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Keep this attribution with exported studies. Photographs are linked and excluded from the bundle.
