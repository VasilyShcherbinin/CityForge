# Ocean Village stepped apartment blocks

The [tower builder](../../src/cityforge/ocean/towers.py) uses the [archived OpenStreetMap plans](osm/README.md) and the local [Environment Agency surface and terrain grids](elevation/). It preserves each mapped footprint and storey total. Widths and directions of the upper terraces are manual interpretations of changes in the grid. The heights come from the samples. No street imagery was used.

## What changed

| Building | Observed pattern | Modelled cumulative heights above local ground, with cumulative levels in parentheses |
|---|---|---|
| [Moresby Tower](https://www.openstreetmap.org/way/184359510/history/8) | Lower northern wing, tall central block, highest strip to the south | 38.83 m (13), 73.33 m (24), 79.11 m (26) |
| [Hawkins Tower](https://www.openstreetmap.org/way/509291786/history/5) | Low southeast edge, main plate and a taller southwest bar | 36.35 m (13), 39.82 m (14), 44.57 m (16) |
| [Alexandra Quay](https://www.openstreetmap.org/way/516805504/history/4) | Southern block, central plate, short terrace and angled northeast wing | 20.44 m (6), 26.32 m (8), 30.14 m (9), 35.88 m (11) |

The district uses a common ground plane at 2.6 m. For each successive exposed plate, the builder takes the median of finite positive local DSM minus DTM values up to 4 m above the whole-building 90th percentile. It recalculates the median within 1.5 nominal storey heights of that centre to reduce the effect of ground returns. Each stage requires at least eight retained cells. The highest plate keeps the whole-building 90th percentile. The program rounds the proportional cumulative storey count while reserving at least one floor for every remaining tier.

## Geometry checks

These results describe the stepped model at dcb85b2. See the [waterfront elevations](frontage.md) for the subsequent balcony changes and updated measurements.

The previous two-tier model put the highest area of Moresby to the north and used a uniform inset at Hawkins. The revised plan gives the three buildings different terrace outlines. The [district roof check](../../src/cityforge/ocean/review.py) casts a vertical ray through every 1 m cell centre lying 1.5 m inside the mapped boundary. It compares the highest hit on the building triangles with that cell’s surface height above terrain. All 2,342 rays hit both versions. The revised meshes also passed the check after conversion to float32.

| Building | Samples | Median absolute error before → after | Cells over 3 m error before → after |
|---|---:|---:|---:|
| Moresby Tower | 441 | 11.10 → 2.66 m | 407 → 202 |
| Hawkins Tower | 274 | 4.86 → 1.20 m | 196 → 90 |
| Alexandra Quay | 1,627 | 4.02 → 0.63 m | 883 → 350 |
| Combined | 2,342 | — | 1,486 → 642 |

These are residuals against the data used to choose and fit the plates. They do not establish survey accuracy. The mapped heights of 80 m at Moresby and 43 m at Hawkins provide a separate plausibility check. There is no comparable mapped height for Alexandra Quay, whose map record explicitly notes an approximate outline.

Moresby and Hawkins still exceed the 25% review threshold for errors over 3 m. Some interior returns vary by tens of metres within a few cells. Possible causes include differences in capture dates, glass surfaces, ground interpolation, edge registration, or a footprint spanning separate structures. The geometric interpretation cannot resolve which applies. Window layout, finishes, balconies and floor divisions remain procedural. Check the inferred low northern wing at Moresby and the southwest roofline of Hawkins against a dated point cloud or measured sections before treating them as reliable.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Contains Environment Agency data © Environment Agency 2022, [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
