# Captains Place courts and balconies

Pass 4 comparison against `runs/photo/SurveyPhoto05/W<number>.png`. The listing photographs below are stored locally in `runs/photo-homes`. They informed the geometry. They do not independently validate it, and the property number on a listing does not identify every neighbouring house visible in its photograph.

## What changed

* At 65 the original short window above the blue steel balcony now extends to the deck. At 67 and 72 the entry changes side. The garage at 72 is dark red. The broad converted window at 73 has a light base, and 78 gains a wider window and plum door.
* The porch footprints at 79–85 split the front elevation into two planes. The camera-facing edges are identified from the actual release masonry, including two adjacent coplanar pieces at 84. The new left-hand porch has cream walls, a tiled lean-to and a dark lamp. A semicircular infill caps the window on the right. The upper return conceals the exaggerated full-height step in the original mesh. The houses at 80, 82 and 84 use their neighbours as evidence. Verify their door colours separately.
* At 87 a shallow roof over a cream porch replaces the apparent plain doorway. The v2 eaves sit low and the upper window size is provisional. At 92 and 93 the reference shows black railings above garages, dark on the left property and blue on the right. The number assignment within this pair is inferred. The entrance sits to the left of each garage. At 98 the pale upper panel may be a blind or solid infill. The model treats it as a panel with a small vent. The right-hand porch against the return wall at 100 has a white door with a fanlight. The next projected house at 101 has a brown door.
* At 108 and 109 the visible balcony edges now have brick cheeks and dark balusters above ground-floor windows. A third repetition in the photo and the blank adjacent wall in Unreal require separate identification. At 110–112 the three projected bays in the v2 footprints receive pitched gable caps, a single arched middle light and recessed entrances. The left garage and two adjacent glazed conversions come from the 112 group photograph. At 113 the wider return retains the v2 roof. The separate 110 photograph shows a different aspect, with hedges and a lean-to entrance. It cannot establish which entrance belongs to each of the gables. Check both elevations before grading.

## Rebuild

Run `photo_courts.build()` from `scripts/unreal` on the Python import path with the repository root as working directory. Exclude `photo_courts.suppress_homes` from the earlier `photo_homes` output. For the other addresses use `photo_homes.build(fronts=True)` to select the updated `photo_captains.frontage` details. The original v2 meshes remain in place. The street environment build checked all 16 replacement IDs against `photo_homes.build()`, tested for finite coordinates and positive triangle area and passed Ruff. Recheck the generated Unreal camera views, especially roof joins, handedness of the garage pairs and the offsets of doors from the paving.

## Local evidence

| Captains Place, Rightmove listing | OSM ID | Local image |
|---|---|---|
| [65](https://www.rightmove.co.uk/house-prices/details/68175ef9-6b4d-4eff-9e99-b042359ed463) | way/184341008 | house184341008.jpg |
| [67](https://www.rightmove.co.uk/house-prices/details/a984bf94-284c-4346-9b66-bab91475eaa9) | way/184341009 | house184341009.jpg |
| [72](https://www.rightmove.co.uk/house-prices/details/45100d40-98f2-424e-932f-88e5c18ae150) | way/184340979 | house184340979.jpg |
| [73](https://www.rightmove.co.uk/house-prices/details/bb8a6fd4-76ff-495b-9d2f-6d8f66cd5a56) | way/184340977 | house184340977.jpg |
| [78](https://www.rightmove.co.uk/house-prices/details/2fe2cb1f-2f79-433d-b8e4-4e128e2271c4) | way/184340989 | house184340989.jpg |
| [79](https://www.rightmove.co.uk/house-prices/details/b6f736ef-8cff-431a-975c-a0d51bbc8527) | way/184340978 | house184340978.jpg |
| [81](https://www.rightmove.co.uk/house-prices/details/e48c05e0-fedb-455d-92b4-b9c20212f849) | way/184340994 | house184340994.jpg |
| [83](https://www.rightmove.co.uk/house-prices/details/347a5ffc-6522-4e9e-853f-b14512c395e3) | way/184341001 | house184341001.jpg |
| [85](https://www.rightmove.co.uk/house-prices/details/8433e57c-1f55-406f-97ba-8d5066780f34) | way/184341005 | house184341005.jpg |
| [87](https://www.rightmove.co.uk/house-prices/details/bfe1043c-dbfb-431f-9d77-9dc4f141eae6) | way/184340956 | house184340956.jpg |
| [93](https://www.rightmove.co.uk/house-prices/details/9ce79435-1336-4fd6-83b7-8847ddb471f8) | way/184340967 | house184340967.jpg |
| [98](https://www.rightmove.co.uk/house-prices/details/366f1ebb-109b-4853-a3a5-8ff21b129bdf) | way/184340962 | house184340962.jpg |
| [100](https://www.rightmove.co.uk/house-prices/details/5333faf6-bdb8-40ef-8e0c-58d4bf56e65a) | way/184340975 | house184340975.jpg |
| [101](https://www.rightmove.co.uk/house-prices/details/9feb14a1-a5c1-4b15-90d9-d77866396f61) | way/184340968 | house184340968.jpg |
| [108](https://www.rightmove.co.uk/house-prices/details/01236a3e-fc7b-4290-81a5-39efa362e956) | way/368686463 | house368686463.jpg |
| [109](https://www.rightmove.co.uk/house-prices/details/f2f4e0c0-7327-4e53-9c10-4440c66c685f) | way/368686529 | house368686529.jpg |
| [110](https://www.rightmove.co.uk/house-prices/details/3a30d2a7-3245-4a57-bf7e-98bdf26090cc) | way/368686703 | house368686703.jpg |
| [112](https://www.rightmove.co.uk/house-prices/details/793f1021-3362-472d-92f1-5f5b7cb99b1b) | way/368687241 | house368687241.jpg |
