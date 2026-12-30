# Canute Road · the ground beside the Frog and Frigate

## Decision

Treat [way 185004157](https://www.openstreetmap.org/way/185004157) and the adjoining small rear strip [way 185004149](https://www.openstreetmap.org/way/185004149) as an enclosed, mostly open site for the survey-era reconstruction. The original extract carries `building=yes` on both and no surveyed height. The v2 export imposed a pair of 6 m blocks. Their 6 m median differences reflect near-ground surface returns. The discrepancy is consistent with a cleared site. It cannot be solved by adjusting storey counts.

Retain both IDs in the historical register. Separate the site treatment from the adjacent [pub](https://www.openstreetmap.org/way/185004142) and the recessed building at [151 Albert Road South](https://www.openstreetmap.org/way/185004156). Neither is part of the correction. The current use and appearance in December 2026 remain unverified.

## Position and evidence

The [CAMRA entry](https://camra.org.uk/pubs/frog-frigate-southampton-188660) locates the pub at 33 Canute Road. The larger polygon touches the pub’s northeast flank. Facing northwest across the street, this is the frontage immediately to the viewer’s right of the narrow green-and-cream pub. Its 38.05 m street edge runs from approximately (−111.16, 239.01) to (−81.27, 262.56) in local east/north metres. The smaller polygon lies behind the street edge at the northeast end. The British National Grid origin is E442960 N110840.

Southampton City Council’s [2022 draft strategic land availability assessment, appendix 1](https://www.southampton.gov.uk/media/dgnjbbxp/draft-strategic-land-availability-assessment-2022.pdf#page=7) identifies a potential redevelopment at 34–35 Canute Road and 133–141 Albert Road South, reference BAR031. The numbering and location suggest the larger land allocation includes this ground. The allocation is larger than the two polygons and does not establish their legal boundaries, construction dates or any completed development. [24–32 Canute Road](https://www.planning.data.gov.uk/entity/1701572) is a separate allocation southwest of the pub.

Four [Pubs Galore photographs](https://www.pubsgalore.co.uk/pubpictures/68483/) inspected on 30 December 2026 show solid white hoarding immediately beside the pub. Small warning signs and a taller white element appear near the pub end. Upper storeys of a recessed brick building are visible. The views show only part of the frontage. Panel spacing, height, gate and hut dimensions, rear boundaries and hardstanding are inferred. The photographs do not directly show the small rear strip. The evidence for treating that strip as open is primarily the elevation grid.

The dates below are submissions, not verified capture dates. Keep these references private and out of source control. Copyright remains with the respective photographers. No permission to redistribute is assumed.

| Photograph | Contributor | Submitted | SHA-256 of inspected response |
| --- | --- | --- | --- |
| [355661](https://www.pubsgalore.co.uk/images/display/68001_68500/68483_2c59e8b3.jpg?w=2) | Peter Ashworth | 8 April 2019 | `026b9cffff7d29fd4f69a45605b45d83677cbc0f1b026c822d4a3a4a48483239` |
| [336103](https://www.pubsgalore.co.uk/images/display/68001_68500/68483_94799489.jpg?w=2) | John McGraw | 11 May 2018 | `2a30de9ad451140f014d7a73109250d6df06a928fab16b84dbf3b235efeb4ebc` |
| [336104](https://www.pubsgalore.co.uk/images/display/68001_68500/68483_4101360e.jpg?w=2) | John McGraw | 11 May 2018 | `d0bb863fb9a7d97392747f9dfc8706549f8f82cfda191dee8ce64e7fd655790d` |
| [336102](https://www.pubsgalore.co.uk/images/display/68001_68500/68483_34683064.jpg?w=2) | John McGraw | 11 May 2018 | `bc73033058964c744ea772b015e01eb6ae290beb3cafbf7b1ef9f5317f57ce76` |

## Recheck against the archived survey

The [1 m Environment Agency composite](elevation/README.md) gives surface heights above local terrain in `osm/profiles.npz` under `heights` in centimetres. The composite year does not date an individual return. Use the unrounded [Itchen polygons](osm/itchen.geojson) and sample pixel centres strictly inside them at E440720.5 + column and N112439.5 − row. The same inset fallback as [the paired roof check](../../scripts/audit/roof_compare.py) uses 0.35 m on the small strip because the 1.5 m inset leaves only 7.82 m². There are no missing cells in either polygon.

| Way | BNG centroid, m | Area | Full cells below 1 m | Inset | Inset cells | Median | p90 | Maximum inside inset |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 185004157 | 442858.29, 111097.73 | 673.41 m² | 586 / 672 | 1.5 m | 516 | 0 m | 0.24 m | 2.05 m |
| 185004149 | 442872.50, 111113.72 | 41.56 m² | 42 / 42 | 0.35 m | 31 | 0 m | 0.28 m | 0.68 m |

The large polygon has 496 of 516 inset samples below 1 m. All 20 full-polygon returns over 3 m fall outside the inset. The lack of any roof-height returns in the core rules out modelling a continuous two-storey block for this survey. Edge effects, small structures, fencing and planting remain possible. Do not report a zero roof error for a site without a roof.

Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under ODbL 1.0. Contains Environment Agency data © Environment Agency copyright and/or database right 2022, all rights reserved, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
