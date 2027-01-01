# C060 | The Bargate

OSM way/27050359. The [Unreal detail layer](../../scripts/unreal/precinct_bargate.py) uses the measured frame of the [existing gatehouse](../../src/cityforge/architecture/bargate.py). Its south-west corner is (-973.442, 792.086) m in the district ENU frame. The south wall runs towards (-957.102, 792.284). The 16.342 m span, 14.33 m depth and 10.48 m ODN site datum remain unchanged.

## Evidence and limitations

The following photographs were inspected on 30 December 2026 and used for fitting. They remain under runs/precinct/bargate and are excluded from distributed materials. The camera comparisons are qualitative. There is no independent surveyed camera match.

| Source | Reading | SHA-256 |
| --- | --- | --- |
| [AlanFord, 7 June 2005, public domain](https://commons.wikimedia.org/wiki/File:Southampton-Bargate.jpg) | Frontal south. The 2023 perspective correction shows the pointed middle passage and four gated openings, dark infill, dressed reveals, rubble texture and a stepped return on the right. | bc55a2b582ad201781a9981781ba5598c76c771cb3d6015033c689139fbf2894 |
| [Christophe.Finot, Commons date 2006, CC BY-SA 2.5](https://commons.wikimedia.org/wiki/File:Southampton_-_Bargate_04.JPG) | Oblique south. Slender iron guards between merlons, repeated mouldings on the upper windows and layered portal dressings. | df5f79bbc9d5d8bd708665ae4777408cc9027a1bcee0322082a65a549f18b60c |
| [Carlesmari, EXIF 14 August 2008, CC BY 3.0](https://commons.wikimedia.org/wiki/File:Bargate%27s_back_fa%C3%A7ade,_george_III,_sun_clock.JPG) | South detail. Diamond leading, three-lobed window heads, stone figure with bent arm and Roman dress, sundial above. | 4a74a10c382775bd28c863bc370853252af0c4bdf296907bd225f5fb115b2132 |
| [Geni, April 2021, CC BY-SA 4.0](https://commons.wikimedia.org/wiki/File:Bargate_2021.JPG) | North after lion restoration. Golden supporters, tall standards, pale stepped pedestals, weathered shields, narrow banding across the entrance paving. | 9474d2a6220203f95f22ad244c0086035b1d4f2d6cad5db289b53457dd30b978 |
| [Partonez, 18 July 2021, CC BY-SA 4.0](https://commons.wikimedia.org/wiki/File:Southampton_Bargate_at_Dusk_(1).jpg) | The north flagstaff, flanking battlements and pointed arch silhouette remain visible at dusk. | 5179486c6a47e96222d4c6ad9b1f68fa728dea211c26ce1063726053f91f5ba5 |
| [High Street, Geograph 4398703](https://commons.wikimedia.org/wiki/File:Bargate,_High_Street_-_geograph.org.uk_-_4398703.jpg) | Earlier C060 source reused for street context. Approach paving and lighting vary across years. See source for attribution and licence. | 53598b35e680436bf6409b187b743ac31d6d181a87217f46a1fb840f2b224255 |

## Inspection

B17 and C060 show the older pale, evenly coursed southern face and simple niche. The new layer gives the rubble faces uneven joints and shallow relief, adds diamond leading, a carved figure, guards and sundial detail, and deepens the five opening surrounds. B18 faces the north heraldry. The earlier dark sentinels gain a sculpted golden surface, upright staffs and recessed plinth panels. Their proportions, fine carving and heraldic devices remain interpretations. The alignment and width of the projecting side returns need further survey. The retained cylindrical towers still differ from the photos.

B19 looks through the previously round, dark passage. The new lining draws the curve to a point with successive arch bands, flanking stone courses and darker borders around the centre paving. The ribs inside are inferred. The paving follows the existing terrain and does not change driver access. Cars remain excluded by the original building mask. The two openings on either side of the passage remain gated.

Standalone Blender export retained 23,688 stone, 13,478 plain and 1,843 paint triangles. No triangle of the new layer intersects the central test prism from -1.49 to 1.49 m across, 0 to 14.35 m into the passage and 0.34 to 2.36 m above the local building datum. This checks the added detail independently of the driving grid. The earlier roof residuals still describe the earlier version. They do not validate the new flagstaff or carving.

## Render review

The comparison uses the same cameras in SurveyGrove04 and SurveyPrecinct02. B17 confirms the pointed openings, added stone relief, diamond panes and figure. The rubble remains more rectangular than the southern photographs and the joints are quite dark in direct sun. In B18 the golden supporters and staffs are visible in shade. B19 shows an open sightline to the street beyond, paving bands and recessed portal layers. The middle of the vault stays very dark. The flagstone borders terminate abruptly at the older street paving, which still needs a continuous layout on the wider approach.
