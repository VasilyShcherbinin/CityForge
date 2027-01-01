# Above Bar tree bark

[Bark Platanus](https://polyhaven.com/a/bark_platanus) by Dimitrios Savva,
Poly Haven, supplies the flaking brown and grey bark. This is a visual
approximation for urban plane trees. The scan location and date are unknown,
and the choice does not establish the species of any surveyed tree.

The [Poly Haven asset licence](https://polyhaven.com/license) identifies these
maps as [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
The script fetches only three PNGs from the original asset. Preview images,
site text and other library content are excluded.

## Rebuild

From the project root, the first command checks the cache and fetches missing
or damaged originals. The second works from the verified local files alone.

```powershell
.venv/Scripts/python.exe scripts/unreal/grove_textures.py
.venv/Scripts/python.exe scripts/unreal/grove_textures.py --offline
```

The [build script](../../scripts/unreal/grove_textures.py) pins the SHA-256
of each [original download](https://api.polyhaven.com/files/bark_platanus).
The three 2048 x 2048 PNGs were retrieved on 30 December 2026. A fresh
cache uses about 53 MB of downloads in `runs/grove/pbr/`. Both packed
outputs go to `unreal/CityForge/Saved/Grove/Textures/`. Both locations are
ignored by Git. A download with an unexpected digest fails before replacing
the cached file.

## Sampling

The [asset dimensions](https://api.polyhaven.com/info/bark_platanus) give a
1.50 x 1.50 m repeat, or 13.65 texels per centimetre at 2K. Map the long
axis of the stem along V and wrap U around the trunk. Keep the texture scale
in metres as branches narrow. The output files preserve the high byte of
each original 16-bit channel. No tint or sharpening is baked into the maps.

| Output | UE sampling | Channel means in bytes |
| --- | --- | --- |
| `T_G_Bark_Color.png` | sRGB on, default colour compression | 85.95, 71.16, 59.62 |
| `T_G_Bark_Packed.png` | sRGB off, linear masks compression | 124.87, 127.99, 223.77 |

Mean decoded linear albedo is (0.0993, 0.0683, 0.0486). RG holds the
DirectX tangent normal XY. Decode with `2 * RG - 1` and reconstruct positive
Z using `sqrt(saturate(1 - dot(XY, XY)))`. Keep the green direction as
supplied. Blue holds linear roughness, averaging 0.878 after quantisation.
BC5 would discard that channel. The greyscale source requires explicit
16-bit reduction because a direct RGB conversion clips these values to white.

## Checks

The online and offline builds produced byte-identical outputs in the project
environment. Each colour and normal channel and each roughness sample matched
the high byte of its input. A deliberately corrupted temporary cache failed
offline verification and recovered on the next online run.
