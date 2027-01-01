# Guildhall Square planting

The [City Council proposal of 16 April 2007](https://www.southampton.gov.uk/moderngov/Data/Cabinet/20070416/Agenda/ShowDocumentaspPKID4567.pdf#page=19)
describes twelve trees in angled lines flanking the event space with stone
seating. This is the design count. Individual positions, spacing and surviving
tree numbers have not been surveyed.

## Photographic evidence

- [John Lucas, 8 September 2022](https://commons.wikimedia.org/wiki/File:Southampton_Guild_Hall_-_geograph.org.uk_-_7305572.jpg)
  looks west towards the portico, close to B03. Small raised crowns frame
  the pedestrian space and leave a clear approach between them.
- [Basher Eyre, 22 February 2011](https://commons.wikimedia.org/wiki/File:Guildhall_Square_in_late_February_-_geograph.org.uk_-_2297742.jpg)
  shows the opposite view with compact clipped crowns along the margins.
  Both images are Geograph CC BY-SA 2.0. SHA-256 for the February JPEG
  is b454514c2fa915d2179989e7e614dc732a7bee1fd1e450db5c31d7afe5cc2d1a.
- [Guildhall study](portrait-guildhall.md) records the Lucas checksum and
  two closer views by Graeme Wall (2017) and JThomas (2022) that show
  clear space at the entrance and along West Marlands Road.

References were viewed locally in runs/portrait/guildhall. No pixels are
incorporated into the assets.

## Reconstruction and checks

scripts/unreal/grove_square.py adds six pairs spaced 7 m apart east of
West Marlands Road. The two rows diverge towards Above Bar Street. Existing
trees by Above Bar remain in place. The new crowns approximate the compact
silhouette with scaled forms 1 and 3. Species and precise pruning are unknown.

Run the following from the repository root with SurveyPortrait02 available.

```powershell
runs/street-venv/Scripts/python.exe -c "from scripts.unreal.grove_square import build; t=build(); assert len(t)==12 and t==build()"
```

The offline check uses the 8 m terrain triangles for root heights and
rejects occupied cells within a 5 by 5 cell patch around each stem. Ground
ranges from 16.25 to 16.79 m ODN. The closest occupied cell centre in
SurveyPortrait02 was 2.77 m away. Check B03 for the unobstructed central
axis and B06 for the clear western forecourt after importing.
