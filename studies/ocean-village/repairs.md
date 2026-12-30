# Southampton street repairs

[Compare 15 camera pairs](../../demo/ocean-village/repairs/index.html) · [Street audit workflow](../../scripts/audit/README.md) · [Unreal handover](../../docs/UNREAL_HANDOVER.md)

The comparison uses the Terminus Terrace build as its baseline. The 15 views cover 11 buildings. Each side has a frames.json file recording the model, camera and image hashes. Drag left to see the whole revision. The comparisons show geometry changes. Reference photographs remain in the private audit.

## What changed

- [Tudor House](https://tudorhouseandgarden.com/wp-content/uploads/sites/2/2022/12/TH-Garden-Summer.jpg) gained timber framing, gables and diamond panes. [Wyndham Court](https://commons.wikimedia.org/?curid=9139892) gained open supports and a courtyard ramp. Ground-floor units under the flats are excluded from independent roof comparisons.
- [Victoria Road](https://newtonscott.com/wp-content/uploads/2019/11/20-22-Victoria-Road-Woolston.pdf) has new shopfronts at Flame Grill, Sublime Tanning, Southern Aquatics, Superdrug and Olaf’s Tun. The signs reflect reference dates and can differ from current occupants or map labels.
- [Beestons](https://www.dignityfunerals.co.uk/locations/hampshire/woolston/beestons-funeral-directors-woolston) has projecting windows. [The Old Library](https://fieldpalmer.com/properties/woolston-no-chain-stunning-open-plan-living/FPWCC_69031176720) has a stepped corner. [Pear Tree Church](https://static.wixstatic.com/media/4bb08b_2867620d0c66474c8ae348e51290dbfb~mv2.jpeg) has a bellcote. The separate [Peartree Green United Reformed Church](https://gb.britishlistedbuildings.co.uk/101302133-peartree-green-united-reform-church-peartree-ward/photos/242209) has its taller gable on the western wing.
- [St Mary’s Stadium](https://www.stadiumguide.com/stmarys/) gained glazing, lettering, supports and access doors. Two additional exterior photos confirm the broad arrangement. The entrance canopy, paved forecourt and truss depth need further work.

## Elevation checks

The site datum stays fixed. For 78 shopfronts the generator moved the openings up to meet sloping ground. It samples 13 points 23 cm outside the façade, uses the 85th percentile plus 4 cm and skips small rises or insufficient headroom. Southern Aquatics rose 2.13 m and Flame Grill rose 1.56 m. Both formerly obscured fronts are visible. The nearest-edge check samples a different point. Its 80 readings over 1 m include 30 adjusted buildings and 50 without adjustments. Inspect Carers Together (way/815018158) next. A large reading alone cannot distinguish a buried doorway from a split-level building.

Median absolute roof differences in metres against the same Environment Agency observations used to guide reconstruction follow. Lower is closer. The results show the cost of some silhouette changes. Recheck the three regressions before treating the models as height accurate.

| Building | Previous | Current |
|---|---:|---:|
| United Reformed Church | 1.59 | 0.74 |
| Pear Tree Church | 0.94 | 0.73 |
| Tudor House | 0.94 | 1.25 |
| Beestons | 1.00 | 1.23 |
| Wyndham Court | 1.33 | 1.39 |

## Replay

Use the handover build commands, then render each terrain model with the same survey. Choose a separate output directory per model.

```sh
blender -b -t 8 --factory-startup --offline-mode --python-exit-code 1 --python demo/ocean-village/render.py -- --source runs/repair/city/model.glb --survey demo/ocean-village/repairs/poses.json --width 920 --samples 6 --out runs/repair-repeat
```

Map © OpenStreetMap contributors, ODbL. Elevation © Environment Agency 2022, OGL v3.
