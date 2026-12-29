# The Bargate, Southampton

A second site for the automatic roof experiment. [Queries](sources.json) and [file hashes and observations](results.json) accompany the three inputs.

- [Footprint](footprint.geojson) from [OpenStreetMap way 27050359, version 14](https://www.openstreetmap.org/way/27050359/history/14). The single exterior ring preserves the eight way vertices in order, with the first vertex repeated to close the polygon. Coordinates are longitude then latitude. © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Keep the map-derived geometry and attribution together.
- [Last-return surface](https://environment.data.gov.uk/dataset/9ba4d5ac-d596-445a-9056-dae3ddec0178) and [terrain](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc) from the Environment Agency 2022 composites. Contains Environment Agency data © Environment Agency copyright and/or database right 2022. All rights reserved. Licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Actual capture dates per cell are unknown.

Both GeoTIFFs cover eastings 441975–442015 and northings 111620–111660 in British National Grid (EPSG:27700). Each has 40 rows north to south and 40 columns west to east at 1 m spacing. Each band contains 1,600 valid finite samples in metres above Ordnance Datum Newlyn.

## Independent input check

Use the [Southampton projection procedure](../../docs/architecture/11-southampton-evidence.md), with OSTN15 and WGS84 coordinates approximated as ETRS89. The polygon area is 213.697 m². For zero-based row r and column c, retain cell centres (441975.5 + c, 111659.5 − r) strictly inside the polygon. Subtract the terrain from the surface without filtering.

Of 215 retained cells, 26 fall below 2 m, especially near the north and west edges. Elevated cells extend beyond the southern and eastern outline. A mismatch between the outline and surface is plausible. No manual shift was applied. The median is 10.511 m and the highest sample measures 13.320 m above terrain at E 442001.5, N 111643.5. These observations describe the sampled grid. They do not establish independent roof accuracy, arch clearance or the shape of individual architectural features.
