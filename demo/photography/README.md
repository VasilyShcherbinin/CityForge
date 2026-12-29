# The Bargate in three lights

[Compare views](index.html) · [Overcast](overcast.png) · [Golden hour](golden.png) · [After rain](rain.png) · [Original materials](original.png)

All four images are Blender 5.3.1 Cycles renders of the [architecture studio](../../docs/architecture/14-architecture-studio.md) Bargate. The camera is 1.56 m above the model datum with a 34 mm perspective lens. The reference uses the imported colours, a flat ground plane and the overcast sky. The three finished views use AgX, adaptive sampling up to 96 samples, denoising and a common camera at 2100 × 1400. Exposure and sky orientation differ. The comparison shows the combined effect of materials, scene dressing and lighting.

## Rendering decisions

- [Materials](materials.py) projects world-scale UVs onto the original meshes. A vertex-colour and component rule assigns stone, iron, reflective glazing, enamel and brass. Diffuse, roughness and normal maps supply detail. Height and noise modulate damp staining. The sandstone tint approximates lighter limestone. The setts use an enlarged 6.7 m repeat for readability at street level.
- [Street](street.py) adds shopfronts, trees, leaves, bollards, paving bands, lights and carving detail. The street layout, names, vegetation, lamps and dusk lighting are illustrative. Glazing uses a surface shader and simulated interior glow. The puddles vary roughness, normal strength and a reflective coating. There is no water simulation.
- [Render](render.py) checks the unedited model against the studio report before rendering. The templates and verified GLB stay unchanged. These Cycles materials are separate from the interactive viewer and any future Unreal materials.
- The three packed scenes include ten external images each. The local copies in runs/bargate-blender are generated files outside Git. They open directly in Blender. Use the commands below to rebuild them on another machine.

## Reproduce

Follow the [root setup](../../README.md) first. From the project root, build into a fresh directory. Only the initial asset fetch needs a network connection.

```sh
.venv/bin/cityforge architecture --site bargate --out runs/light-source
.venv/bin/python demo/photography/assets.py --fetch
.venv/bin/python demo/photography/assets.py
blender -b --factory-startup --offline-mode --python-exit-code 1 --python demo/photography/render.py -- --source runs/light-source/bargate/model.glb --width 2100 --samples 96 --out runs/light-study overcast golden rain
blender -b --factory-startup --offline-mode --python-exit-code 1 --python demo/photography/render.py -- --source runs/light-source/bargate/model.glb --width 2100 --samples 20 --out runs/light-study original
blender -b --factory-startup --offline-mode --python-exit-code 1 --python demo/photography/render.py -- --source runs/light-source/bargate/model.glb --width 2100 --samples 96 --out runs/bargate-blender --pack overcast golden rain
```

Add `--gpu` after the standalone `--` for Metal rendering on a supported Mac. The three published scene renders used Metal on an M4 Pro. CPU is the portable default. Noise and denoising can differ across devices. For a separate gallery, copy index.html alongside the four PNGs.

## Credits

[Asset manifest](assets.json) records pinned SHA-256 digests and source URLs. Poly Haven CC0 materials include [Sandstone Cracks](https://polyhaven.com/a/sandstone_cracks) and [Medieval Blocks 06](https://polyhaven.com/a/medieval_blocks_06) by Rob Tuytel and [Cobblestone 04](https://polyhaven.com/a/cobblestone_04) by Charlotte Baglioni. The skies are [Kloofendal Overcast](https://polyhaven.com/a/kloofendal_overcast_puresky) by Greg Zaal, [Qwantani Sunset](https://polyhaven.com/a/qwantani_sunset_puresky) and [Kloppenheim 01](https://polyhaven.com/a/kloppenheim_01_puresky) by Greg Zaal and Jarod Guest.

[Building evidence](../../studies/second-site/README.md) · [Façade references](../../studies/second-site/facades.md). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Contains Environment Agency data © Environment Agency copyright and/or database right 2022, [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
