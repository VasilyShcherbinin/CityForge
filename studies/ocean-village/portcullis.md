# Portcullis Apartments · Platform Road

[Three paired views](../../demo/ocean-village/portcullis/index.html) · [City selection](../../demo/ocean-village/index.html#way/367779305) · [Geometry](../../src/cityforge/ocean/conversions.py)

[OSM way 367779305](https://www.openstreetmap.org/way/367779305) has four levels. The [Planning Inspectorate decision, paragraph 15](https://acp.planninginspectorate.gov.uk/ViewDocument.aspx?fileid=57850692#page=3) identifies the former office use and limited external changes. The [Platform Road listing](https://www.rightmove.co.uk/properties/95693115) provides the frontal photograph used for design and comparison. Its capture date and photographer are unknown. The 656 × 305 reference was inspected on 30 December 2026, SHA-256 f947e167159e5ff5902cbc0373190e667cf683f0d0fad2639270f1930380dcf4. No redistribution rights assumed. The reference stays outside version control.

The 39 visible internal divisions suggest 40 bays. Three upper rows, a dark screened ground level, a left-hand doorway and a rooftop enclosure replace the generic balconies and brick. The mapped outline and 12.34 m elevation-derived main roof height are unchanged. Plinth and panel heights, colour, depth, door width and rooftop plant size are visual estimates. The camera is approximate. The side and rear need independent photographs. The upper glazing uses the existing Glass material. Reflections are simulated. Only explicitly registered conversions select this profile.

The old terrain model starts with hash 46038355 and the revised one with 85046e87. Full SHA-256 values are in each frames.json. The 384 elevation samples give median absolute differences of 0.04 m before and 0.05 m after. Cells over 3 m difference went from 19 to 17. These are internal height checks. They cannot verify the façade. The other 4,977 records retained their per-face positions and colours.

Use the [handover build](../../docs/UNREAL_HANDOVER.md) with the revised source. To reproduce the new images from the repository root run the following command. Use the v1 terrain file for the earlier view and a separate output directory.

```sh
blender -b -t 8 --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --source runs/city/model.glb --survey demo/ocean-village/portcullis/cameras.json --width 1120 --samples 12 --out runs/portcullis-repeat
```

Map © OpenStreetMap contributors, ODbL. Elevation © Environment Agency 2022, OGL v3.
