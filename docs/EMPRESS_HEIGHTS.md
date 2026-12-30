# Empress Heights · College Street, Southampton

[Comparison viewer](../runs/empress/index.html) · [Revised audit](../runs/quality/Empress03/index.html#way/31119372) · [Previous assessment](../runs/quality/drive/index.html#way/31119372) · [Study and control points](../studies/ocean-village/empress.json)

The local driving map is `/Game/CityForge/Empress03/L_Empress03`. The original `L_Drive` and `L_CityDetail` remain available. The car still starts on Canute Road. Empress Heights stands about 300 m north of the start at Threefield Lane and College Street. The original browser viewer still shows the v2 model.

## What the photographs changed

The generic mesh for [way 31119372](https://www.openstreetmap.org/way/31119372) used a single 19.19 m roof and five rows of openings. [Lawtech's project account and photographs](https://www.lawtechgroup.co.uk/portfolio/empress-heights-principal-contractor-lawtech-group-ltd/) show a taller corner, two-storey commercial frontage, dark masonry, light render, reddish panels, inset terraces and glazing. Lawtech reports eight storeys at the highest point and approximately 24.65 m height. Its aerial photograph shows cladding work in progress. The measured roof zones include a northern wing around 25 m, lower wings around 19 m and a lower central surface near 10 m above the site datum. These are modelled elevations based on the Environment Agency grid. They do not establish the internal floor levels or the podium layout.

The [letting agent's exterior images](https://hlp.co.uk/property/college-road-southampton/) informed commercial glazing, the staff entrance and narrow planting beds. The [Council for Aluminium in Building project image](https://c-a-b.org.uk/aluminium-projects/empress-heights/) provides additional context for eaves and balcony profiles. The published views may predate the cladding replacement. No map panoramas were used. Photographs were inspected on 30 December 2026. Original capture dates are unknown. Keep local copies private. No photographic pixels are embedded in meshes or committed to the repository.

The first pass reproduced the split roof and upper envelopes. Richmond Street showed a reversed stair and balcony arrangement. The next pass corrected the order, narrowed the ground-floor glazing, added spandrels and adjusted the roof breaks. The last pass fitted the sloping pavement and planted beds. The rear, individual flat layouts, blinds, shop entrances, bay widths, rails, garage shutter and rooftop equipment remain approximate. In the renders, Richmond Street is darker than the source and the rail glass reads as opaque. Some roof edges and the junction pavement still need work. The generated frontage has no new collision, and the driving grid retains the original footprint.

## Reading the comparison

Open a camera tab and drag the divider. **Reference photograph** is available for College and Richmond. **Roof traces** overlays the manually traced College Street skyline and the two projected meshes. The three other tabs show fixed Unreal cameras. All original and revised images were rendered from the same poses within each pair. The fitted photographs have perspective and lighting differences. Control-point RMS residuals were 29.12 px on a 740 × 1043 grid and 21.54 px on a 740 × 525 grid. The College Street camera was constrained to the street after an unconstrained fit placed it inside a neighbouring building.

| Test | Original | Empress03 |
| --- | ---: | ---: |
| Shared inset roof samples | 1,709 | 1,709 |
| Median absolute difference against DTM plus nDSM | 5.69 m | 0.355 m |
| Inset cells over 3 m | 1,258 | 190 |
| Median absolute difference over all 1,964 footprint samples | 5.70 m | 0.395 m |
| Full footprint cells over 3 m | 1,466 | 330 |
| Median projected skyline difference across 619 College Street columns | 26.8 px | 4.0 px |
| 90th percentile skyline difference | 92.35 px | 34.12 px |

The audit's earlier 5.66 m figure uses a single site datum and relative heights. Replaying that method gave 5.66 m and 1,260 cells over 3 m. The table uses absolute elevations and identical cell centres for both meshes. The skyline compares geometry projected onto one annotated image, excluding other buildings and trees. It measures profile alignment, not general photorealism. Both the photographs and the original LiDAR informed the design. These are internal checks. The revised grade B is provisional. The new map has 80 B, 4,832 C and 66 D records. Previous reviews remain scoped to their original build.

## Replay on Windows

Use the [Drive](UNREAL_DRIVE.md) setup with its two Python environments, original v2 viewer and GLB, the existing UnionBase and Frontages exports, and the [CityDetail](UNREAL_DISTRICT.md) materials. Close the source CityForge editor for batch jobs. Use a fresh revision name. Run from the repository root.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/run_empress.ps1 -Level Empress03 -Fetch
node scripts/audit/test_facade_compare.mjs
.venv/Scripts/python.exe -m pytest tests/ocean -q
```

The fetch flag downloads only the two selected Lawtech originals into ignored local storage if absent. Omit it to work offline. A changed checksum or aspect ratio requires rechecking the correspondences. On this machine the build is already present. Use `-Recapture` instead of `-Fetch` to reopen both maps and refresh their captures with the existing matching generated files. Use a different level name for changed geometry. The intermediate survey, comparison and capture outputs under runs/empress are working files. Archive that folder locally before starting another study revision. The browser smoke test requires Chrome and the Node dependency described in [Building quality](BUILDING_QUALITY.md).

The export verifies exact triangle identities across the source chunks and existing Union Castle edits. It removes 571 above-foundation triangles and 12,812 inferred trim triangles while retaining 94 foundation triangles and verifying 862,202 other triangles in the replacement files. The new model has 79,530 triangles. The editor installs eight cleaned meshes and four new material groups on a copy of Drive. A separate editor process reopens that copy and checks geometry counts and vertex colours before capturing. Rebuilding does not itself change the user's SouthamptonMap project.

```powershell
$target = "$HOME\Documents\Unreal Projects\SouthamptonMap\SouthamptonMap.uproject"
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/install_empress.ps1 -Project $target -Level Empress03
```

Test the installed map using the [Drive validation command](UNREAL_DRIVE.md#rebuild) with `/Game/CityForge/Empress03/L_Empress03` and `-log=EmpressValidation.log`. All 16 control checkpoints passed on the installed map. The route tests handling near the start and does not drive around this building. Once tested, repeating the installation with `-UpdateShortcut` backs up the original Drive shortcut under runs/empress and changes its map argument. It refuses unexpected links or different existing assets. The updated audit can be opened directly through the comparison viewer.

## Reuse for another building

Choose the subject by OSM ID. Search contractor, architectural and property pages for exterior photographs. Confirm the subject, side, date and rights manually. Record a source and digest for each image. The program does not attempt unsupervised subject identification.

* Provide image dimensions at annotation scale. Control rows are local east, north, height above the study datum, pixel x and pixel y. The camera seed is east, north, elevation ODN, azimuth counterclockwise from east, pitch up and horizontal FOV in degrees. Supply ground and upper controls at multiple depths and constrain the acceptable camera area. Skyline traces use pixel coordinates from the upper left.
* Run `scripts/audit/photo_pose.py` to verify images and fit poses, then capture the untouched map. The tool rejects cameras inside indexed buildings and excessive residuals. Inspect for trees, clipping and orientation.
* Adapt the site-specific mesh, subtraction and level scripts to the new building and its active layers. Use ENU metres with elevations above ODN for the triangle archive. The original release model is immutable.
* Use `scripts/audit/roof_compare.py` for paired roof checks and `scripts/audit/facade_compare.py` for skyline and view comparisons. Review the actual renders. Publish a separate quality map with `scripts/audit/quality.py --drive --revision <study-output>` after the checks pass. The comparison gate requires two distinct photo references, a better median skyline fit, adequate coverage and a revised median roof discrepancy at most 2 m with no more than 25% of hits over 3 m.

Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under ODbL. Contains Environment Agency data © Environment Agency copyright and/or database right 2022. All rights reserved. Licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
