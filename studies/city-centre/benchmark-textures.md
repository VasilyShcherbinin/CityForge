# City Centre benchmark textures

Run from the CityForge checkout with the project Python environment. The first
command fetches seven pinned source files (about 168 MB) and writes six PNGs.
The second command regenerates the same maps from the verified local cache
without contacting either provider.

```powershell
.venv/Scripts/python.exe scripts/unreal/benchmark_textures.py
.venv/Scripts/python.exe scripts/unreal/benchmark_textures.py --offline
```

The cache is `runs/benchmark/pbr/`. The script checks SHA-256 on every input,
including cache hits. A changed download fails the build. Review the source,
licence, scale and channel layout before updating any pin. Only the three
named map members of the ambientCG ZIP are read. The six 2048 x 2048 RGB8
PNGs go into `unreal/CityForge/Saved/Benchmark/Textures/`. Both directories
are ignored by Git.

## Source and scale

All three materials are [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
under the [Poly Haven](https://polyhaven.com/license) and
[ambientCG](https://docs.ambientcg.com/license/) asset terms. These are
visual proxies. No site-specific material survey is implied.

| Key | Asset and creator | Square tile side | Mean sRGB (0-255) | Mean linear roughness |
| --- | --- | ---: | --- | ---: |
| Brick | [Brick Wall 006](https://polyhaven.com/a/brick_wall_006), Jan Burghardt, Poly Haven | 3.0 m | 172.67, 116.31, 83.03 | 0.789 |
| Stone | [Tiles 143](https://ambientcg.com/a/Tiles143), ambientCG | 2.0 m | 216.85, 179.98, 141.37 | 0.335 |
| Paving | [Concrete Pavement](https://polyhaven.com/a/concrete_pavement), Charlotte Baglioni, Poly Haven | 1.8 m | 127.41, 116.38, 102.38 | 0.864 |

Brick has weathered red faces, pale mortar and mixed header and stretcher
courses. Its roughly 39 courses per tile give a pitch near 77 mm. Check
the bond against each facade before using it on modern stretcher brickwork.
Stone is a warm, lightly stained limestone with a smoother finish than
weathered civic ashlar. Paving uses warm-grey concrete flags as a substitute
for cut stone. The rectangular units measure about 600 x 300 mm.

## Unreal sampling

- `T_B_{Key}_Color.png` carries the source albedo. Enable sRGB.
- `T_B_{Key}_Packed.png` stores DirectX tangent normal X, normal Y and
  roughness in RGB. Disable sRGB. Use linear sampling with all three
  channels preserved. BC5 normal compression drops roughness.
- Decode XY with `2 * RG - 1`, reconstruct positive Z with
  `sqrt(saturate(1 - dot(XY, XY)))` and normalise. No green inversion is
  needed. Sample roughness directly from B.
- Use the same UVs for both maps. With coordinates in centimetres, divide
  the projected position by 300, 200 or 180 respectively. Keep courses
  level. Vary horizontal offsets between buildings and add subtle tint or
  wear over larger distances to reduce visible repetition. The source tiles
  repeat at their native scale.
- The script preserves tones and channels apart from reducing 16-bit RGB
  sources to 8-bit. Apply any local tint, normal strength or roughness
  changes in the material so the original scans remain reproducible.
