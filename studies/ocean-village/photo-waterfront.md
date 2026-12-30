# Ocean Village Pass 4 waterfront study

30 December 2026. The changes in `scripts/unreal/photo_waterfront.py` are additive meshes in v2 east, north and up metres. They reuse the release GLB and the existing hotel transform. The photos below informed the changes and cannot independently establish a photographic match. No photographic pixels are embedded in the assets.

## Southampton Harbour Hotel · way/508688901

Compared HGP Architects’ [basin view](https://hgp-architects.co.uk/wp-content/uploads/hgp_architects-harbour_hotel-5-1536x864.jpg) and [roof view](https://hgp-architects.co.uk/wp-content/uploads/hgp_architects-harbour_hotel-7-1536x864.jpg) with `runs/quay/Quay03/HotelBasin.png` and `runs/quay/Quay03/HotelAbove.png`. Local photographs are `runs/harbour-detail/5.jpg` and `runs/harbour-detail/7.jpg`. See [camera controls and digests](harbour-poses.json).

* The dark double-height room in Unreal loses the fine bright curtain-wall divisions seen on the bow. The new silver face strips follow the twelve existing uprights and the head, intermediate rail and sill. The exterior stairs gain slim supported handrails above the existing sloping cheeks.
* The aerial photograph shows a bright rim enclosing the plant deck, articulated ductwork and rows of dark furniture on stepped terraces. Added a rounded low parapet, segmented ducts, louvres on the existing fan housings, wider slatted tops and chair caps on the existing five rows of dining groups.
* The photograph captures illuminated rooms at dusk. Daylight rendering will still differ. No lights or reflections were painted on the windows. Equipment type, table sizes, railing heights, roof setbacks and the exact stair alignment remain estimates. Highest new point is 28.92 m ENU, below the original 29.16 m fan tops. This pass retains the original massing and jetty.

## Admirals Quay · Moresby Tower way/184359510 and Hawkins Tower way/509291786

Compared [Geni’s April 2015 basin photograph](https://commons.wikimedia.org/wiki/File:Moresby_Tower_across_the_marina.JPG) and [Subtlemammoth’s west view](https://commons.wikimedia.org/wiki/File:Moresby,_Hawkins_towers.jpg) with `runs/quay/Quay03/MoresbyBasin.png` and `runs/quay/Quay03/TowersWest.png`. Local copies are `runs/quay/moresby-basin.jpg` and `runs/quay/moresby.jpg`. Both are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). See [camera poses and digests](tower-poses.json).

* From the basin Moresby’s brown vertical element appears as a thin red line behind the balcony stack in Unreal. The photograph shows a broad ribbed surface with a column of small windows and a narrow glazed strip. Hawkins shows a related arrangement from the west, with its balconies on the opposite side.
* The additions project from the existing terracotta groups by an estimated 1.17 m on Moresby and 1.10 m on Hawkins, just inside the depth of the nearby balcony fronts. They cover the previous flush core lights and carry new framed openings. The GLB supplies the width and each floor elevation for 21 Moresby tiers and 11 Hawkins tiers. Both towers gain dark edges to balcony decks and top rails plus joints on the silver cladding.
* The projection, colour, vertical board spacing and exact opening positions are inferred. Check the new apparent core width and lateral offset against a second oblique basin view. The tower crown silhouette, podium returns and previously reported roof-height discrepancies remain unresolved. The photos do not isolate every ground-floor shop. No tenant identity, signage, or changes to the separate retail ways 410661848, 509291787 and 519433062 were inferred from them.

## Rebuild check

From the repository root with `runs/v2/glb/CityForge/{model.glb,report.json}` available, run the following in PowerShell.

```powershell
runs/street-venv/Scripts/python.exe -c "import sys; sys.path.insert(0,'scripts/unreal'); import photo_waterfront as p; print({k:sum(map(len,g.parts.values())) for k,g in p.build().items()})"
```

The geometry check produced 6,536 hotel triangles, 11,202 Moresby triangles and 5,842 Hawkins triangles. All triangles had positive area. For visual review, repeat the four cameras above in the integrated Unreal level. Compare the exposed core width, adjacency to the projecting balconies and the readability of the hotel glazing and roof edge before assessing a grade.
