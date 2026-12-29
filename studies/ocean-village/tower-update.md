# Ocean Village · tower and Channel Way review

This pass covers nine mapped footprints. The three primary benchmark photographs below now inform the geometry. Their grades describe consistency with those views. The additional sources also informed modelling and should be excluded from future independent checks.

## Western towers

- [Subtlemammoth’s landward view](https://commons.wikimedia.org/wiki/File:Moresby,_Hawkins_towers.jpg) places Moresby on the right. The revised west face limits the rust finish to the low northern wing. The broad silver rainscreen has horizontal ribbon windows and a narrow balcony stack against the taller glazed edge. The [panel supplier’s account](https://bpindexblog.co.uk/2016/04/27/award-winning-admirals-quay-development-chooses-trespa/) supports the metallic aluminium-grey finish. The [NACWL basin view](https://nacwl.com/menu/admirals-quay/) shows distinct brown vertical elements against the glazed southern faces of both towers. A narrow balcony stack sits beside the brown panels at Moresby. The upper glazed strip extends further across the facade to match the high corner returns in the elevation grid.
- [Geni’s 2021 marina view](https://commons.wikimedia.org/wiki/File:Ocean_village_2021.JPG) shows a narrow orange return below the upper Hawkins floors. The revised building has one orange strip on the right of the southeast elevation, grey upper cladding, a glazed left edge and dark deck fronts. The distant photograph cannot resolve the exact window pattern.
- [David Martin’s pontoon photograph](https://commons.wikimedia.org/wiki/File:Ocean_Village_Marina_-_geograph.org.uk_-_6172961.jpg) guides the southeast corner of Alexandra Quay. Alternating paired windows and balcony openings sit above a glazed shopfront with a dark fascia and turquoise sign detail. White piers project beyond the frames. The photograph omits the roof. The storefront width, setback, terrace depths and details towards the rear are estimates.

The [plateaus](../../src/cityforge/ocean/towers.py) retain their mapped storey totals. The [new elevations](../../src/cityforge/ocean/tower_faces.py) reuse the low podium's glass, deck and retail components. The older [waterfront report](frontage.md) describes the preceding pass. The landward Moresby camera now keeps the smaller tower in view.

## Channel Way

The [Banana Wharf restaurant photograph](https://www.bananawharf.co.uk/restaurants/ocean-village) shows the sloping rooftop, glazed waterside colonnade, red awnings, five broad balcony tiers and timber-coloured upper floors. The [Channel Way builder](../../src/cityforge/ocean/channel.py) follows this evidence on way 395874324 and carries the sloping top into the adjoining Sirocco Court section. Two further wings are only partially visible. The lower north section is inferred from the measured fall in roof height. The footprint labelled Pitcher & Piano in the archived map gets the neighbouring pale corner treatment and stacked decks visible at the right of the restaurant photograph. The mapped pub tag is marked disused and should not be read as evidence of current occupation.

The two Mistral ways have five upper apartment levels in the map. A [Knights Porter listing for 32 Mistral](https://inspectreuk.blob.core.windows.net/xmluploadedfiles/6c628a7d-1011-20af-6c31-aefd722a78a3/Sales_Brochure_-_Mistral.pdf) describes double doors onto a Juliet balcony and a large double-glazed bedroom window. The model repeats these elements provisionally. Colour, service plinth, distribution of balconies and exact window dimensions are inferred. The two wings need exterior photographs before any visual sign-off.

Each of the six footprints uses a separate plane estimated by least squares on inset elevation samples within 4 m of the 90th percentile. Two refits discard residuals above 1.25 m. A plane describes the predominant slope only. Exposed stair cores, canopies and roof plant can depart from it. The shared walls between adjacent footprints omit projecting balconies. The five-storey map annotation for the tall Sirocco section is in tension with the approximately 29 m elevation and the adjoining slope. The seven upper divisions over its base are provisional.

## Rechecked roof differences

The figures compare against the same local Environment Agency grid used for fitting. All sample rays hit the triangle meshes. Errors refer to absolute height differences above the local ground plane. Values are internal fit diagnostics.

| Building / way | Cells | Median before → after, m | Cells above 3 m before → after |
| --- | ---: | ---: | ---: |
| Moresby · 184359510 | 441 | 2.66 → 2.51 | 204 → 197 |
| Hawkins · 509291786 | 274 | 1.23 → 1.18 | 89 → 90 |
| Alexandra Quay · 516805504 | 1,627 | 0.63 → 0.63 | 348 → 347 |
| Banana Wharf · 395874324 | 353 | 1.52 → 0.17 | 44 → 3 |
| Sirocco Court 65–114 · 184359507 | 225 | 1.25 → 0.04 | 6 → 5 |
| Sirocco Court 1–64 · 184359498 | 393 | 0.67 → 0.08 | 7 → 5 |
| Pitcher & Piano footprint · 184359496 | 561 | 1.01 → 0.22 | 109 → 95 |
| Mistral · 217749398 | 372 | 0.32 → 0.08 | 1 → 1 |
| Mistral · 217749937 | 395 | 0.61 → 0.09 | 1 → 1 |

Moresby and Hawkins remain above the 25% flag threshold. One more Hawkins cell exceeds 3 m after the balcony change. The western edge of the former pub footprint also shows lower returns that warrant a second view. The model does not resolve this distinction between the podium and main tower.

Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under ODbL. Contains Environment Agency data © Environment Agency copyright and/or database right 2022 under [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
