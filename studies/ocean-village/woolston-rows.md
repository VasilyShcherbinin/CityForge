# Centenary Quay · the 36 townhouses

The [replacement geometry](../../scripts/unreal/woolston_rows.py) covers the final rows beside Victoria Road and John Thornycroft Road in Woolston. These are later developments on land with older survey returns. Deleting the buildings to match a nearly empty height grid would be a mistake.

## Evidence

* The [Southampton council panel report for 22/00588/REM, 11 October 2022](https://www.southampton.gov.uk/moderngov/documents/s57887/2200588REM%20CQ%20Phase%206%20Panel.docx.pdf#page=4) describes two to three storeys facing Victoria Road and two and a half facing the John Thornycroft Road extension. It also locates refuse stores at the front. The planning proposal and the later sales plans differ on bedroom counts.
* [Crest Nicholson's development plan and illustrations, pp. 4–7](https://www.crestnicholson.com/uploads/pdf/media/brochures/24265-development-brochure.pdf#page=5) show four groups of eight, and one of four. The north arrow points left on the plan. Read the long top edge as Victoria Road. The brochure identifies the first 32 homes as four-bedroom designs and the separate four as three-bedroom homes. The [developer's launch announcement](https://www.crestnicholson.com/your-crest-experience/latest-news/crest-nicholson-launches-family-homes-at-centenary-quay-woolston) corroborates the 32 four-bedroom homes. The perspectives are design illustrations.
* [Field Palmer's Victoria Road listing](https://www.onthemarket.com/details/20099911/) dates that particular home to 2024. The [front photograph](https://media.onthemarket.com/properties/20099911/1635840600/image-0-1024x1024.jpg) shows three brick levels, a horizontal masonry band, paired long windows, a shallow canopy, glazing guards, grey frames, square kitchen windows, dark downpipes and brick bin stores with ventilation slots. These details informed the model. No precise address or extrapolated completion date is inferred from the photograph.

Checked on 30 December 2026. The photograph's acquisition date and reuse rights are unknown. Keep both originals in private reference storage. No image pixels or drawings are included in the geometry. SHA-256 for the developer PDF is `07acf30635dad70a360e2af8c88509b341d1f65f953027178e413df811683cf1`. The Field Palmer JPEG is `886d5cf70c61805bab25542447c40830e14b0c28f6add4236fd00ab06d90eb22`.

## Model interpretation

| Frontage | OSM ways | Interpretation | Approximate eaves / rise above eaves |
| --- | --- | --- | --- |
| 142–172 Victoria Road, even | 1354212906–1354212921 | Hexham, three full floors with pitched roof | 8.28 / 1.94 m |
| 150–165 John Thornycroft Road | 1522867693–1522867700 and 1522865802–1522865809 | Filey, two floors plus a dormer loft | 5.65 / 3.80 m |
| 174–180 Victoria Road, even | 1522869248, 1522869247, 1522869246, 1354229758 | Separate three-bedroom group, two-storey profile inferred | 5.65 / 2.72 m |

The four-way grouping of eight houses follows the orientation and proportions in the development plan. Individual plan handedness, roof pitch, heights, exact brick colours, rear windows, blind positions and the last four elevations remain estimates. The exterior brick envelope is mapped to each of the four original polygon corners. Window reveals, canopies and bin stores are separate details. Clear Juliet guards use only metal edges and fixings because the shared glazing shader is opaque. Ground comes from the same two triangles per 8 m terrain cell as the existing model. The entrance elevation is stepped to a 150 mm increment above the highest sampled front datum. Stepped entries, gardens and outdoor landscaping have not been individually surveyed.

## Why the grades need date context

The [2022 Environment Agency composite and projected map inputs](osm/README.md) predate the completed scheme. Individual return dates are unknown. Using the [roof comparison](../../scripts/audit/roof_compare.py) inset and pixel-centre rules against `osm/profiles.npz` gives the following surface heights above terrain.

| Quay03 group | Buildings | Inset cells | Below 1 m | Median |
| --- | ---: | ---: | ---: | ---: |
| John Thornycroft Road, D | 16 | 254 | 252 | 0 m |
| Victoria Road Hexham, D | 11 | 130 | 123 | 0 m |
| Victoria Road southern row, D | 4 | 67 | 64 | 0 m |
| Victoria Road 160–168 even, C | 5 | 61 | 17 | 2.55 m |

The five C buildings are included because they belong to the same eight-house terrace as 158, 170 and 172. Their old models were only 2.58–3.44 m tall. All 512 sampled positions have revised roof hits. The 2022 heights cannot validate these new roofs. Preserve the original error values for historical review and obtain a later surface survey to test absolute height.

Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Contains Environment Agency data © Environment Agency copyright and/or database right 2022, all rights reserved, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
