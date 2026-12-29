# National Oceanography Centre, Southampton

The [district audit](audit.md) identified this as the largest source of roof height discrepancies. The previous 23.30 m flat roof covered wings of very different heights. The [revised model](../../src/cityforge/ocean/noc.py) uses the three courtyard rings and exterior of [OSM relation 366200, version 14](https://www.openstreetmap.org/relation/366200/history/14) with the [local Environment Agency grids](elevation/README.md).

## What was fitted

I inspected one-metre roof samples in a frame rotated 35.35° south of east about E442635.02 N110493.10. Four parallel ridges and eight elevated square areas are evident around the courtyards. The western wing is substantially lower. The zone boundaries, ridge lines and square core shapes are hand-selected for this building.

The model clips each zone to the mapped plan. It estimates pitched roofs from median heights in 1 m bands measured perpendicular to each ridge, using the median pairwise slope. For the cores it selects elevated returns above 90% of the campus-wide p90 height, then fits separate outer and central medians. The western block and southeastern spur use local medians. Fitting excludes cells at or below 3 m. The fitted height range is approximately 9.08–27.93 m above ground.

## Check against the source

The check uses all 10,026 in-grid cell centres inside the footprint inset by 1.5 m, including low returns. It casts vertical rays against the reloaded GLB triangles, taking the topmost intersection. This measures agreement with the fitting data. It does not establish independent accuracy.

| Measure | Previous single roof | Revised campus |
|---|---:|---:|
| Samples hit | 10,026 | 10,026 |
| Median absolute difference | 6.33 m | 0.23 m |
| Absolute difference above 3 m | 9,116 | 566 |

The projected union of upward-facing roof triangles has 0.99997 intersection over union with the source footprint. All three courtyards remain open. Rounding and export account for less than 0.03 m² of roof overlap in each courtyard.

## Limits

Around 983 m² of the mapped campus lies beyond the raster. Only eight interior cells constrain the southeastern spur, so its extended roof remains particularly uncertain. The data cannot confirm plant, window layouts, materials or floors per wing. Vents, colours and glazing are illustrative. The mapped five levels cap the number of window rows. Adjacent zones have internal faces and are intended for exterior viewing.

Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Contains Environment Agency data © Environment Agency copyright and/or database right 2022, [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
