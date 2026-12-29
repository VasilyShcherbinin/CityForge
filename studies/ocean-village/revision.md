# Ocean Village · 49-building review

[Open Harbour Lights](../../demo/ocean-village/index.html#way/53669936) and select **Compare renders**. The slider uses matching Blender cameras and lighting for two versions of the local model. It does not show reference photography. **Before and after** lists the six landmark records covered by four camera pairs. **Original 49** retains the whole batch. **Automated flags** shows the 28 outstanding cases. Human assessments remain independent. Where the browser retained notes from the previous model, they appear separately.

## Interpreting the numbers

The [per-building record](batch.json) pins the original GLB from commit f6b2490, its replacement and the three input hashes. Every item includes the initial reasons, old and new measurements, remaining flags and the next evidence to collect. The viewer shows this comparison only for the matching replacement GLB. Changes affecting geometry require a new review. The metric is the absolute difference in metres between the highest triangle at a cell centre and the Environment Agency surface minus ground model. These are **in-sample** checks. They cannot confirm a façade, measure real-world accuracy independently or prove that a building is current.

Across the 47 records with unchanged sampling coverage, 16,373 of 32,596 differences exceeded 3 m before revision and 3,623 after the [façade pass](frontage.md). Two cases are excluded from that comparison. The [cinema](cinema.md) projects over 597 of 651 inset cells after replacing its solid box. The parent outline around the Royal Albert Hotel now excludes the hotel, removing 89 inset samples and clearing the duplicate obstruction. The original map remains unchanged.

| Building | Median before | Median after | Next check |
|---|---:|---:|---|
| [National Oceanography Centre](noc.md) | 6.33 m | 0.23 m | Survey edge and southeast spur |
| [Moresby](towers.md) | 11.10 m | 2.66 m | Upper setbacks |
| Hawkins | 4.86 m | 1.23 m | Diagonal bar |
| Alexandra Quay | 4.02 m | 0.63 m | Connecting terrace |
| Savannah House | 3.62 m | 0.89 m | Corner and attic levels |
| Lucia Foster Welch residence | 6.93 m | 0.56 m | Wing junctions |

## How the other roofs were handled

- Savannah House has three mapped levels. The 1 m profile suggests an east–west ridge over the western arm, a north–south ridge over the southern arm and a raised corner. The inferred upper windows, brickwork and roof finish need photographs. Four other mapped gables use the lower median error of the two principal ridge directions. Pitch rise is bounded between 0.9 and 3.3 m.
- The Lucia Foster Welch parking footprint has peaks roughly every 9.1 m along its long axis and a lower strip along part of its eastern side. The model uses repeated transverse gables, a lower annex and illustrative high windows. Its internal arrangement is unknown.
- For 18 other candidates, the [roof fitter](../../src/cityforge/ocean/roofs.py) tries cuts along the minimum rectangle axes with at most two levels of subdivision. It ignores returns below 2.5 m during fitting only. Each side needs at least 18 returns and 13% of the parent samples. Median heights must differ by at least 2.4 m. The decrease in summed absolute errors must exceed both 25 m and 17%. Fifteen buildings met these conditions. The other three retained their generic exterior. Roof checks still include low returns.
- The level conflict check remains active for the generic, gabled and stepped-wing groups. Peak height includes the roof, so an unusually high ratio may represent attic space. Small samples, podiums underneath tower returns and near-ground footprints remain unresolved where the data cannot support a replacement. See the [initial audit](audit.md) for context.
- A flat margin supports the three buildings that cross the western survey rectangle. It adds no elevation evidence. The narrowest decorative elements, internal intersections between adjoining volumes and all inferred materials require further review before construction or simulation use.

## Replay

Build both versions with the [district instructions](README.md) from their respective checkouts. Keep the original model at runs/ocean/review-base.glb and the revised one at runs/ocean/model.glb. The original checksum is recorded in batch.json. Recreate the paired files with the revised rendering script and the existing sky cache.

```sh
blender -b --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --width 1600 --samples 40 --out demo/ocean-village/before --source runs/ocean/review-base.glb cinema campus towers savannah
blender -b --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --width 1600 --samples 40 --out demo/ocean-village cinema campus towers savannah
node demo/ocean-village/bundle.mjs runs/ocean
```

The released views used Metal. Devices may differ slightly. Map © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). Contains Environment Agency data © Environment Agency copyright and/or database right 2022, [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Poly Haven lighting, CC0.
