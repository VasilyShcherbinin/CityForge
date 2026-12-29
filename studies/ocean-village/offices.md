# Ocean Way and Mermaid Way offices

[Office geometry](../../src/cityforge/ocean/offices.py) uses the [local OpenStreetMap extract](osm/README.md) for outlines, IDs and storey counts. For each building I examined the inset [Environment Agency height grid](elevation/README.md). The pitched offices use hand-fitted ridge locations, eaves and crests. OVIC uses the median of its roof samples. The visual sources below informed the models, so they cannot independently establish accuracy.

| Building | OSM way | Floors | Median roof difference before → after | Errors over 3 m |
| --- | --- | ---: | ---: | ---: |
| Tagus House | 53669904 | 4 | 1.83 → 0.49 m | 0 of 520 |
| Enterprise House | 53669914 | 5 | 1.39 → 0.18 m | 6 of 494 |
| Ocean Village Innovation Centre | 218461028 | 5 | 0.46 → 0.27 m | 60 of 531 |
| Prospect House | 53669889 | 3 | 1.35 → 0.27 m | 1 of 230 |
| Meridians House | 53669900 | 3 | 1.10 → 0.13 m | 17 of 473 |
| Grove House | 509286281 | 3 | 1.20 → 0.14 m | 0 of 252 |

## Photographic support

- **Tagus House.** The [LSH and Vail Williams brochure](https://s3-eu-west-1.amazonaws.com/agents-society-assets-files/d4383fee4deafea9f3fe5969a93a0087-6397_LSH_4ppA4_TagusHouseUpdate_AW3.pdf) shows the entrance, long elevation and floor layout. The white projecting gable, brick bands, paired columns and ribbed canopy follow these views. I inferred that the higher east roof zone and the entrance coincide from the road, parking layout and elevation data. The rear is approximate.
- **Enterprise House.** [HLP’s front and rear views](https://hlp.co.uk/property/ocean-village-southampton/) show a projecting gabled entrance tower, tall glazed bays, buff brick and shallow arches. The tower is on the north extension of the mapped plan. The other window positions and arch profiles are approximate.
- **Ocean Village Innovation Centre.** The [operator’s exterior view](https://www.oceanvillage-ic.co.uk/wp-content/uploads/2026/07/1799-14-1536x1024.jpg) shows pale brick, horizontal shades, dark window frames, timber panels and a curved balcony corner. The model follows the two straight corner edges in the map. Façade spacing, sign positions and shading depths are illustrative. The inside of the L-shaped footprint has low returns that may indicate an overextended wing. Check this against newer mapping before changing its outline.

## Roof studies

**Prospect, Grove and Meridians** have three mapped levels and similar pitched roofs about 13 m above ground. The survey resolves a north–south ridge at Prospect, an east–west ridge at Grove and perpendicular runs at Meridians. The neighbouring brick office visible at the right of the Tagus brochure cover provides context only. The elevations, openings and entrance placements of these three remain inferred. Obtain street photographs before treating them as verified façades.

The table measures the absolute difference between the highest model triangle and the same raster used for fitting, over all inset sample centres. These are geometric consistency checks. All sample centres intersected a roof in the isolated mesh test. The six offices were also inspected in four Blender previews. No external photograph or brochure is redistributed.
