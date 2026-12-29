# Ocean Village elevation evidence

These are unmodified 1 m GeoTIFF responses from the Environment Agency’s 2022 [last-return surface composite](https://environment.data.gov.uk/dataset/9ba4d5ac-d596-445a-9056-dae3ddec0178) and [terrain composite](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc). The [WCS queries](sources.json) cover E442550–443400 and N110450–111250 in British National Grid (EPSG:27700). Each file contains 800 rows × 850 columns of float32 metres relative to Ordnance Datum Newlyn. Cell centres are (442550.5 + column, 111249.5 − row) with zero-based indices.

Both files contain 680,000 finite samples and zero declared missing cells. Local heights are surface minus modelled terrain. Cells over water often have the same value in both rasters, including −2.57 m. Such cells cannot establish water depth, tide level or vessel positions. Some land cells produce negative differences. The composite year does not establish when an individual roof was surveyed.

## Footprint check

The [probe](probe.py) tests eight [mapped buildings](../osm/ocean.geojson) wholly within the raster. It retains all cell centres strictly inside each polygon, then repeats after a 1.5 m inward buffer to reduce mixed edge returns. The [results](results.json) include SHA-256 checksums, counts and unfiltered percentiles. Rounded values below refer to metres above terrain.

| Building | All cells | Core cells | Core median | Core p90 | Core maximum |
|---|---:|---:|---:|---:|---:|
| Moresby Tower | 591 | 441 | 70.91 | 79.11 | 82.04 |
| Hawkins Tower | 413 | 274 | 39.60 | 44.57 | 45.45 |
| Alexandra Quay | 1,999 | 1,627 | 25.60 | 35.88 | 38.49 |
| Southampton Harbour Hotel and Spa | 2,121 | 1,757 | 19.93 | 22.97 | 24.13 |
| Sirocco Court | 321 | 225 | 28.35 | 29.52 | 29.87 |
| Banana Wharf | 479 | 353 | 27.87 | 29.36 | 29.99 |
| Harbour Lights Picturehouse | 816 | 651 | 9.58 | 9.80 | 11.99 |
| Ocean Village Multi Storey | 4,365 | 3,778 | 14.66 | 14.85 | 18.14 |

The core p90 can approximate the upper mass while reducing the influence of isolated spikes. It collapses roof terraces and setbacks. At the hotel, 299 mapped cells fall below 2 m, including 141 core cells. Overhangs, open areas, capture dates and map alignment need review before interpreting these low values. No manual shifts or gap filling were applied.

Run from the checkout root to compare the local inputs with the recorded results.

```sh
.venv/bin/python studies/ocean-village/elevation/probe.py | diff - studies/ocean-village/elevation/results.json
```

Contains Environment Agency data © Environment Agency copyright and/or database right 2022. All rights reserved. Licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Building outlines and names © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## City terrain

[Inspect elevations](../../../demo/ocean-village/index.html#terrain) · [Ground data](terrain.npz) · [Mesh generation](../../../src/cityforge/ocean/terrain.py)

The two [pinned 2022 Environment Agency DTM responses](../osm/README.md#extended-map) cover E440720–444160 and N110380–112440 in EPSG:27700. Each of the 7,086,400 cells has a finite elevation. The [preparation script](terrain.py) checks the input digests, transforms and grid dimensions before joining the tiles. Run `.venv/bin/python studies/ocean-village/elevation/terrain.py` from the repository root to regenerate the compressed centimetre grid from those responses. The routine build uses the local grid. Row zero starts at the north edge. Cell centres relative to the district origin are (column − 2239.5, 1599.5 − row) metres.

The ground surface uses an 8 m lattice to keep the 3D viewer practical. The renderer uses the same northwest to southeast cell diagonals as the exporter. The exporter cuts the road, paving, rail and grass triangles at each lattice boundary and diagonal so they follow the same slopes. Thin vertical offsets keep these layers visible. At the stadium, the pitch and a 10 m margin use a common median elevation.

The map and the laser survey disagree near some quays. To avoid slopes descending into the water, the build replaces cells within 2 m of mapped water, cells below 0.35 m and low returns below 2.6 m in the central marina rectangle (|east| < 210 m, |north| < 180 m) with the nearest retained sample. It applies a Gaussian filter with 1.6 m standard deviation before resampling. The mesh stops at the mapped shore. Shoreline elevations are estimates. Water is a level visual surface at zero, with no depth or tide information.

Each building moves vertically as a unit to the median terrain height along its footprint rings sampled at intervals up to 2 m. The stadium uses the pitch elevation. Foundation faces extend into the downhill side. The Bargate is exempt from this infill to keep the passages open. Mapped town walls span local differences across the hillside. Some downhill entrances may need steps and some uphill floors intersect terrain. The height records and roof checks remain relative to the building base. The inspector places its street cameras on local terrain, while the pre-rendered photo comparisons retain the historical flat scene.

Contains Environment Agency data © Environment Agency copyright and/or database right 2022. All rights reserved. Licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
