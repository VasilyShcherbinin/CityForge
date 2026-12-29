# Bargate elevation study

The [building program](../../src/cityforge/architecture/bargate.py) takes the plan width, depth, main wall height and high parapet level from the [site fit](../../src/cityforge/architecture/fit.py). The façade interpretation below was made manually. None of the photographs is bundled or used as a texture.

## Visual evidence

| View inspected | Features used |
|---|---|
| [South elevation, AlanFord, perspective correction by Murgatroyd49](https://commons.wikimedia.org/wiki/File:Southampton-Bargate.jpg) | Five arch openings, iron gates to both sides, continuous sill band, four paired lights, figure in a niche, sundial, western bell and seven broad merlons. |
| [South detail, Christophe Finot](https://commons.wikimedia.org/wiki/File:Southampton_-_Bargate_04.JPG) | Layered arch mouldings, stone courses, circular tracery heads and vertical divisions in the windows. |
| [North elevation from Above Bar, Alexander P Kapp](https://commons.wikimedia.org/wiki/File:%22Bargate%22,_Southampton_-_geograph.org.uk_-_495410.jpg) | Forward gate, flanking drum towers and plinths, a single open passage, paired buttresses and six merlons on the upper gallery. |
| [North detail, Southampton Bar Gate North Side](https://commons.wikimedia.org/wiki/File:Southampton_Bar_Gate_North_Side.jpg) | Projecting corbels, narrow openings, cross-shaped ironwork, shield panels and battlement caps. |

[Southampton Historic Environment Record MSH2240](https://historicengland.org.uk/listing/heritage-gateway/results/record/904ef055-5101-4b4d-a3c1-7382ccfa6c06/MSH2240) identifies the medieval drums, projecting upper gallery, blocked northern posterns and the George III niche. The record describes a round-headed early arch. The model follows the visible pointed surrounds and uses a single pointed tunnel throughout. This simplifies the internal sequence of vaults.

## Dimension choices

The local axes run east along the southern wall, north through the passage and up. The [input check](README.md) gives the map and elevation provenance. Here the map constrains the envelope, while photographs constrain feature counts and approximate proportions.

- In the 840 × 630 review copy of the corrected south view, the principal front spans roughly 700 pixels. Inner gated openings lie about 175 pixels either side of the centre and the smaller outer gates about 270 pixels away. Their model offsets are 0.247 and 0.382 of the plan width. The four upper window centres use offsets of 0.095 and 0.28 of that width.
- The middle opening has roughly 140 pixels between the visible reveals near ground and rises approximately 180 pixels. At 16.34 m over 700 pixels those spans give roughly 3.3 × 4.2 m. Including part of the stepped reveal and comparing the more oblique north view led to defaults of **3.6 m width and 4.6 m height**. Both can be overridden. No camera calibration, laser section or passage clearance survey is available.
- Inner and outer south recesses are 1.83 × 3.77 m and 1.18 × 2.47 m respectively. Their shared blind depth of 34% of the plan depth is a modelling choice. The through opening and all four recesses are Boolean cuts. [Tests](../../tests/architecture/test_bargate.py) check an unobstructed centre and shoulders through all meshes and a back wall inside each recess.
- The north projection spans 54% of the width. Shoulder depth is about 63% of the measured depth, informed by the chamfer endpoints of the outline. A stepped core and two drums approximate the chamfered corners. Drum centres project 0.53 m north of the shoulders and radii are 16.8% of the overall width. Masonry and ornaments can project beyond the mapped envelope. The highest north parapet is tied to the fitted high band. This differs from the single highest raw cell.
- The shield colours, simplified carved figure and paired sentinels, side openings, battlement proportions, courses, roof surfaces and inaccessible interiors remain interpretations. Overlap between decorative meshes is intentional. The gatehouse core is a closed solid, and the assembled exterior serves visual inspection.
