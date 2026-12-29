# Southampton roof reconstruction experiment

[Open the interactive comparison](../../demo/reconstruction/index.html) · [Church report](../../demo/reconstruction/st_marys/report.json) · [Bargate report](../../demo/reconstruction/bargate/report.json)

**Decision.** Use the drafts for massing review. Retain the authored church and keep these candidates outside the release workflow. St Mary’s benefits most from spatially varying roof heights. The Bargate needs independent checks on horizontal alignment and arch clearance.

## Measurements

Mean absolute error in metres against held-out last-return surface minus terrain, including mixed edge cells. Parentheses give the flat baseline. The core excludes a 1.5 m band around every mapped boundary.

| Site | Cells | All | Core | Edge | Model peak | Highest sample |
|---|---:|---:|---:|---:|---:|---:|
| St Mary’s | 1,105 | 1.76 (5.68) | 1.21 (5.01) | 3.81 (8.15) | 53.23 | 53.28 |
| Bargate | 215 | 1.85 (2.16) | 1.26 (1.12) | 2.80 (3.81) | 12.92 | 13.32 |

These errors measure interpolation within the same grid. Nearby samples are correlated. The results cannot establish surveyed accuracy or the true spire height. At St Mary’s, the overall root mean square error of 5.58 m reflects some large misses around the tower. The figure below shows overprediction in orange and underprediction in blue, saturating at 5 m.

![St Mary’s out-of-fold residuals](../../demo/reconstruction/errors.png)

At Bargate the flat baseline wins in the core. A diagnostic shift of the outline one metre south reduces samples below 2 m from 26 to 15. Moving north raises that count to 42. These differences warrant a registration check. They do not justify moving the walls. Both final models use the original map coordinates.

![Bargate automatic draft](../../demo/reconstruction/gate.png)

## Method and limits

1. Read the reviewed [church](11-southampton-evidence.md) or [Bargate](../../studies/second-site/README.md) samples. Check SHA-256, shape, north-up one-metre affine transform, coverage and EPSG:27700. The paired EA product identities supply metres ODN. The adapter accepts only these two registered datasets. WGS84 coordinates are treated as ETRS89 for the pinned OSTN15 transformation.
2. Subtract local bare terrain from the surface. Keep cell centres strictly inside the footprint. Partition 2 × 2 blocks deterministically into five folds. Each test cell receives a prediction from the remaining folds and a baseline equal to their median height. All observations are scored, including ground returns.
3. In each fit, omit samples below 2 m and within 0.6 m of the boundary. Smooth six neighbouring values using spatial and height differences. Extend to segmented map edges by the median of the nearest three values. Reject weak coverage. Triangulate the roof, refining missing boundary edges until preserved. Check projected area and close the sides and base, retaining courtyard holes.
4. Fit once more using the full grid for display. Export one closed GLB solid, run Khronos validation and compare reloaded geometry. Each cells.json row gives local east, north, observed height, held-out prediction and baseline in metres. The GLB axes are east, up, south relative to the northwest corner recorded in report.json. Zero is a flattened local ground reference. Colours, grid and wireframe are viewer overlays.

No church dimensions, tower mask or manually drawn roof zones enter the fit. Source selection and acquisition are manual. The surface has one elevation per horizontal position. It cannot resolve the gate passage, overhangs or interiors. Mixed returns, trees, interpolation and map offsets can create apparent roof features. Compare a dated point cloud and surveyed control before applying any correction.

## Offline replay

Follow the [project setup](../../README.md) and [geospatial setup](11-southampton-evidence.md#reproduce-from-the-repository-root) first. Run from the repository root with fresh output directories.

```sh
export PYTHONPATH="$PWD/runs/ealibs"
.venv/bin/cityforge reconstruct --site st_marys --out runs/replay
.venv/bin/cityforge reconstruct --site bargate --out runs/replay
.venv/bin/pytest -q
diff -r runs/replay/st_marys demo/reconstruction/st_marys
diff -r runs/replay/bargate demo/reconstruction/bargate
node demo/reconstruction/bundle.mjs
```

The bundler reads the reviewed files under demo/reconstruction and checks asset and sample digests. The optional geospatial tests skip when dependencies or the grid are absent. The frozen shell and other trusted builds have no new geospatial dependency.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Contains Environment Agency data © Environment Agency copyright and/or database right 2022. All rights reserved. Licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Keep source links and attribution with the derived files.
