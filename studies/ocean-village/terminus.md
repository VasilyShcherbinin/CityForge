# Terminus Terrace · Southampton

[Compare five identical before and after cameras](../../demo/ocean-village/terminus/index.html) · [Geometry](../../src/cityforge/ocean/terminus.py) · [Tests](../../tests/ocean/test_terminus.py)

## Scope

The north-facing view covers College Keep (183445904), the neighbour of the London Hotel (183445884) and the east terrace at 50–61. The glazed arcade, arched residential openings, short black railings and brick colour follow the street photograph. Eight large bays, the College Keep entrance location, individual door positions and repeated house details are estimates. The façades around the bend are extrapolated. The first fitted roof was retained on College Keep. The terraced row uses two ridge directions and shared nominal heights. Site elevation is still applied per building.

At the south end, the entire 236.89 m² café footprint (way 360082163) was inside relation 2848473. The generator now subtracts the café wing from South Western House before meshing. Both remain selectable. Tests check the combined area, courtyard and absence of plan overlap. The mansard, dormers, chimneys, pale arches and raised rear wing replace the earlier uniform block. Architectural ornament, exact windows, the tower skyline, rear walls and entrances need further verification. No claim of a survey-grade reconstruction is made. Road markings, crossing furniture, planting, other buildings and the railway end of the street are outside this revision.

## Photographs

The following Wikimedia Commons file pages credit their contributors and give licence and capture metadata. The images were consulted on 30 December 2026 and are linked only. Their viewpoints informed the geometry, so the comparisons are visual checks using the same evidence. The camera positions are approximate.

- [Terminus Terrace looking north, Geograph 4237087](https://commons.wikimedia.org/?curid=127367566) informed both facing frontages.
- [London Hotel, Geograph 4053051](https://commons.wikimedia.org/?curid=125984199) shows the white adjoining frontage.
- [South Western House, Geograph 1722339](https://commons.wikimedia.org/?curid=14449864) shows the bays and cornices.
- [South Western House, Geograph 6955228](https://commons.wikimedia.org/?curid=155185581) shows the curved corner and contrasting wings.

## Checks and replay

Terrain checks use the Environment Agency samples that informed the design. South Western House median absolute roof error changed from 2.38 m to 0.81 m after dividing the site. Its sample area changed, and 349 cells still differ by over 3 m. College Keep retained 0.27 m. The 12 houses now have medians of 0.05–0.40 m, with some increases. Geometry and vertex colours for the other 4,962 buildings matched the preceding Portcullis build.

Follow the [handover](../../docs/UNREAL_HANDOVER.md) to produce the terrain model. The camera file and each frames.json pin the poses, model digests and renders. Use the previous local Portcullis city to reproduce the before images.

```sh
blender -b -t 8 --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --source runs/city/model.glb --survey demo/ocean-village/terminus/poses.json --width 1024 --samples 8 --out runs/terminus-repeat
```

Map © OpenStreetMap contributors, ODbL. Elevation © Environment Agency 2022, OGL v3.
