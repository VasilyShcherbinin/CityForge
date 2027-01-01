# Southampton building-by-building review

The fixed parent for this cumulative reconstruction is SurveyOldMatch06.
Its active driving level and quality register agreed. The full spatial pin
holds 4,978 IDs including 4,235 Approximate and nine Suspect. Number C0001
is the first ID in that spatial order. The C prefix is a camera name and
does not indicate grade. Only the original C and D population can change.

## Checkpoints

SurveyCityPass03 covers 63 properties on Victoria Road, John Thornycroft
Road, Bugle Street, High Street, Queensway and East Street. 56 moved to B.
The four southern houses on Victoria Road, the warehouse at C2843 and the
two Gallery records remain C. All 27 Old Town buildings passed the normal
roof check. The 36 Woolston townhouses were built after the survey and
have 512 hits on 512 cells. The 32 identified Filey and Hexham homes
were checked individually against the mapped terrace positions and
[Phase 6 evidence](../ocean-village/woolston-rows.md). The plans establish
the house types, with the first occupied street photographs supporting
the brick detailing. The exact heights, handedness and rear elevations
remain estimates. This exception only applies to those addresses.

The visible High Street passage is closed to vehicles in the driving grid.
The Halfords service approach needs paving, tree clearance and a check of
the small sign lettering. The audit contains design-era signage and does
not assert that any shop is currently trading. Original photos stay external.

### SurveyCityPass06

This map includes the first 63 sites. It adds 414 individual models and
removes old window surrounds and roof pieces left across new elevations.
The garage doors on Carpathia Drive now sit clear of the brick plinth.
No trees were removed. The paired cameras include 73 retaken views after
correcting street heights on Swift and Gainsford roads.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| First four groups | 63 | 56 | 7 |
| Bryanston | 94 | 58 | 36 |
| Carpathia | 56 | 29 | 27 |
| St Mary | 14 | 12 | 2 |
| Glen | 81 | 35 | 46 |
| Gainsford | 66 | 40 | 26 |
| Swift | 103 | 37 | 66 |
| Total | 477 | 267 | 210 |

City totals are 126 Photographically Matched, 875 Recognisable,
3,969 Approximate and eight Suspect. 27 Carpathia Drive moved from
Suspect to Approximate. Median absolute roof error fell from 3.30 to
0.54 m, but three of eleven samples still exceed 3 m. 46 Glen Road has
only seven usable samples. Both fail the normal roof test. Automatic
roof checks alone cannot establish an address or a facade match.

The evidence files link to external photographs. An adjoining frontage
counts only where it can be identified in the frame. A proposed colour
from a neighbouring property does not qualify. See review.json for
each decision. Recheck the blank upper wall at 9 Gainsford, garage at
62 Gainsford, exposed foundation at 20 Glen, upper extension at 52
Bryanston and passage at 81 Swift. Rear walls, site boundaries, steps
and vegetation often remain estimates. Unreal reported near-zero tangents
on some re-exported outer meshes. Their shading needs further inspection.

Each editor pan ran for 180 frames at 1270 by 830 and 100% screen
percentage. Values are in milliseconds except the final column.
These are local offscreen measurements, not a driving benchmark.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.99 | 6.08 | 8.33 | 8.34 | 4608 |
| High Street | 6.51 | 6.59 | 8.33 | 8.34 | 4640 |
| Aerial | 12.59 | 12.66 | 13.06 | 14.20 | 4666 |

### SurveyCityPass07

The cumulative review now covers 702 properties. Of these, 372 reached
Recognisable and 330 stay Approximate. City totals are 126 Photographically
Matched, 980 Recognisable, 3,864 Approximate and eight Suspect. No previous
B or P was lost. The comparison gallery has 707 pairs, including five
control and context cameras. All 50 level files passed transfer verification.

| New group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Church Road | 93 | 39 | 54 |
| College Road | 64 | 29 | 35 |
| Inkerman Road | 68 | 13 | 55 |

Of the previous 477 models, 42 changed geometrically. The Swift Road
review added 17 B grades, Gainsford four, Glen two and Bryanston one.
The 81 Swift opening is visual only. The two smaller passages at the
Hollow remain closed. The revised buildings include a glazed raised
porch at 58 Gainsford, two unequal garage doors at 62, a yellow end
house at 87 Glen and upper lights on the extension at 52 Bryanston.
The roof at 9 Gainsford remains higher than shown in the sale photograph.

Church Road arches now use a true triangle fan to avoid submillimetre
slivers in their painted infill. The build still reports near-zero tangents
on some meshes including brick. Check the bay caps at 132 and 134 Church,
the party roof at 74 and 76, the College Road entrances at 15 to 19 and the
missing rear extension at 25. Number 60 Church has only seven roof samples.

[Eight suspect site notes](pending/sites07.json) include dated imagery
metadata, National Grid positions, tile references and individual findings.
The May 2025 aerial has quoted accuracy of 8.47 m. It supports context
checks alongside the mapped plots and survey. It cannot resolve small
boundaries by itself. No reference photographs or tiles are redistributed.
Site C2819 appears to be parking. C3683 belongs to Broad Green despite
the nearest-road label. Keep both open until independently resolved.

Offscreen pan results use the same settings as the preceding checkpoint.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.97 | 6.06 | 8.33 | 8.34 | 4635 |
| High Street | 6.45 | 6.55 | 8.33 | 8.34 | 4635 |
| Aerial | 12.55 | 12.63 | 13.04 | 14.00 | 4661 |

### SurveyCityPass08

This revision covers 919 buildings with 924 paired views. The previous
702 per-ID triangle arrays matched exactly. The four new groups add 217
sites. Ninety more buildings reached Recognisable. The register now holds
126 Photographically Matched, 1,070 Recognisable, 3,775 Approximate and
seven Suspect. All 52 level files passed transfer verification.

| New group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Broad Green | 14 | 9 | 5 |
| Northbrook Road | 72 | 21 | 51 |
| Obelisk Road | 61 | 27 | 34 |
| Mortimer and Lower Mortimer | 70 | 33 | 37 |

The mapped north end of Broad Green, C3683, moved from Suspect to
Approximate. Street and garden photos show a green end house with a
white lobby below the row's unbroken flat roof. The model follows the
13.34 m ODN roof and original plan. Thirteen of 26 height residuals
still exceed 3 m at this end, so the overlap with the footprint needs
another survey. At the southern end, check the addresses of the green
and ochre pair before assigning their colours. Their photographed
canopy crosses a different party wall from the initial model.

Northbrook's unnumbered footprints require particular care. See the
per-ID address notes and the open views at 5, 6, 9, 32 and 73.
Revisit 72 and 74 Obelisk for entrance placement, and 59 for the blank
return. Recheck the apron at 36 and 45 Lower Mortimer and the base of
102 Mortimer. C2553 has only three survey samples. No trees were removed.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.96 | 5.94 | 8.33 | 8.34 | 4634 |
| High Street | 6.40 | 6.60 | 8.33 | 8.34 | 4666 |
| Aerial | 12.54 | 12.73 | 13.18 | 14.49 | 4692 |

### SurveyCityPass09

The register now covers 1,311 revised properties through 1,316 matched
camera pairs. Of 392 new models, 142 reached Recognisable. The citywide
register holds 126 Photographically Matched, 1,212 Recognisable,
3,633 Approximate and seven Suspect. The 706 reviewed properties still at
Approximate have individual notes in review.json. None of the prior
Recognisable or Photographically Matched grades changed.

| New group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Victoria Road | 116 | 28 | 88 |
| Bridge Road | 82 | 27 | 55 |
| Weston Grove | 58 | 32 | 26 |
| John's Road | 53 | 33 | 20 |
| Vineyard Close | 40 | 14 | 26 |
| Longmore Avenue | 43 | 8 | 35 |

The original 919 triangle arrays changed only at three shutters, C2553,
C2787 and C2851. The corrected front at C2851 now fits below the fascia.
At Broad Green, C3549, C3554 and C3562 have revised colours. The green
and ochre units share a hood, but the absolute addresses remain unverified.
Use the mapped footprint in local metres to identify a property. The
original survey latitude and longitude can describe a street camera shared
by multiple properties.

Three Victoria Road side walls generate elevated gutters at C0993, C1017
and C1061. C1049 has a plausible facade but only seven inset roof samples.
Check the hip pairs and drive walls on Bridge Road, the landing at Grove Court,
the shared porch heights on Vineyard Close, and the overhanging gutter at
22 Longmore. Retake 11 and 31 Longmore from beside the trees. Conservation
of the parent tree inventory leaves some obstructed views. The original
street images are linked for study and are not included in the repository.

Offscreen pan results in milliseconds except where indicated.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.88 | 6.08 | 8.33 | 8.34 | 4658 |
| High Street | 6.41 | 6.64 | 8.33 | 8.34 | 4690 |
| Aerial | 12.57 | 12.78 | 13.20 | 14.47 | 4716 |

### SurveyCityPass10

This revision adds 356 models and revisits 41 earlier meshes. The
1,672 camera pairs cover 1,667 properties and five wider views. The
new groups account for 149 promotions. Of the previous properties,
11 on Vineyard Close, five on Weston Grove, four on Victoria Road and
three on Longmore Avenue reached Recognisable. The city now contains
126 Photographically Matched, 1,384 Recognisable, 3,461 Approximate
and seven Suspect records. The audit retained all earlier B and P grades.

| New group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Brintons | 57 | 17 | 40 |
| Florence Road | 44 | 22 | 22 |
| Victoria Road shops and adjoining properties | 57 | 27 | 30 |
| Swanage Close | 34 | 13 | 21 |
| Laurel Close | 28 | 14 | 14 |
| Radstock Road | 27 | 11 | 16 |
| Norton Close | 22 | 14 | 8 |
| Northumberland Road | 57 | 20 | 37 |
| Poole Road | 30 | 11 | 19 |

The three stray eaves on Victoria Road have gone. The shared entrance
roofs on Vineyard Close now align across steps. Grove Court has a hipped
roof and upper landing door. On Longmore Avenue the converted garage at
22 has its own eave, but its pipe still extends above that roof. Views
C0648, C0894 and C2390 were retaken on both levels. The three previous
baseline views are archived with the local Pass 09 comparison. No trees
were removed. Remaining issues include missing boundary planting, driveway
steps on Laurel Close, an occluding tree at 23 Swanage and a misidentified
shop sign at 36 Victoria Road. Eight Northumberland properties have fewer
than eight usable roof samples.

The survey reader now partitions the original city map once per batch.
All 1,311 previous survey records matched exactly when recomputed on the
Pass 09 mesh. Paired image checks run in parallel with unchanged ordering,
size, luminance and digest checks. The per-level poses.json accompanies
the verified hashes. Each profile below uses the same offscreen panning
sequence, with times in milliseconds.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.94 | 6.24 | 8.33 | 8.34 | 4676 |
| High Street | 6.45 | 6.82 | 8.33 | 8.34 | 4708 |
| Aerial | 12.59 | 12.84 | 13.29 | 14.25 | 4734 |

### SurveyCityPass11

The 1,983 pairs cover 1,978 buildings and five wider views. This pass
adds 311 IDs and revises 66 existing meshes. One is Heather Court, C1500.
The study associates it with Oak Road and retains the original Inkerman
Road address in the input data. The tree across the new view obscures
the entrance. This building stays Approximate.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Carolyn Close | 20 | 9 | 11 |
| Derby Road | 53 | 27 | 26 |
| Oak Road including C1500 | 38 | 14 | 24 |
| Millbrook Road East | 39 | 21 | 18 |
| Lake Road | 27 | 16 | 11 |
| West Road | 24 | 12 | 12 |
| Waverley Road | 32 | 12 | 20 |
| Garton Road | 26 | 10 | 16 |
| Hewitts Road | 21 | 12 | 9 |
| Manor Road South, Tranby and church hall | 32 | 12 | 20 |

These streets contributed 145 new Recognisable buildings. Three further
promotions came from 22 Longmore Avenue, 2 Laurel Close and 23 Swanage Close.
The small annexe now has a correctly terminated rain pipe. The bay at
No. 2 has canted sides under a tiled cap. Its plinth still needs pale brick.
The view at No. 23 now clears the tree. C1500 and C2977 were recaptured on
both levels. The previous parent images are archived locally. The 62
driveway revisions on Swanage and Laurel follow the terrain continuously.
The legible replacement signs at C1494 and C1549 do not establish the
shopfronts. The upper openings at 5?7 Hewitts meet the eave too closely.
The ramp rail at Peartree Church Hall intersects the pavement.

Twelve new properties lack eight usable roof samples, ten on Derby Road
and two on Lake Road. Garton C2142 and C2143 exceed the 25% limit for
errors above three metres. Earlier conflicts at C2629 and C3683 persist.
The city now contains 126 Photographically Matched, 1,532 Recognisable,
3,313 Approximate and seven Suspect. All prior P and B grades remain.
Of the 3,320 unresolved IDs, 1,054 have a model and review in this series.
The remaining 2,266 include the seven Suspect sites. All 53 transfer files
verified, all 125 tests passed and no trees were removed.

Offscreen panning measurements in milliseconds, with local memory in MB.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.86 | 6.22 | 8.33 | 8.34 | 4721 |
| High Street | 6.46 | 6.76 | 8.33 | 8.34 | 4689 |
| Aerial | 12.53 | 12.96 | 13.30 | 14.49 | 4716 |

### SurveyCityPass12

The reopened level has 2,340 paired camera views covering 2,335
building IDs and five wider views. This checkpoint adds 357 properties
and revisits 46 earlier meshes and the bay colour at 2 Laurel Close.
The replacements for C1500, C2092, C4257 and C4405 have new views
on both levels. The previous pairs are preserved locally.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Mandela Way | 63 | 11 | 52 |
| Nichols Road | 23 | 11 | 12 |
| Hartington Road | 21 | 6 | 15 |
| Surrey Road | 14 | 11 | 3 |
| Defender Walk and Road | 24 | 6 | 18 |
| Oswald Road | 17 | 11 | 6 |
| Ailsa Lane | 17 | 2 | 15 |
| Portsmouth Road | 48 | 12 | 36 |
| Old Northam Road | 54 | 22 | 32 |
| The Polygon | 33 | 16 | 17 |
| Bernard Street and Jessie Terrace | 43 | 31 | 12 |

The new streets account for 139 promotions, with another 25 from
revisiting prior models. The revised porch and shared fascia at 22
Longmore Avenue now match the reference. The hedge is missing. The
replacement view of Heather Court resolves two dormers and the entrance
under a canopy. The left bay is still partially obscured. The paired
Garton Road entrances and window divisions are clearer, although
the central stack is missing at Nos. 1 and 3. The ramp at Peartree
Church Hall now has a visible rail above the verge.

At 123 to 133 Bernard Street the original wall meshes extended into
five marina material batches. Rebuilding the seam removed 1,494
overlapping triangles at the six houses. Independent FBX checks
confirmed preservation of the remaining faces, UVs and colours.
The bridge toll corridor has 7.1 m of clear width and at least
4.56 m of clearance above sampled terrain in the exported geometry.
This is a static measurement. The nearest lamp still crosses the view.
An extra upper sash at 83 Bernard Street, high lawns on Defender Road
and the obstructed Portsmouth Road shop at C1929 need attention.

Nine new IDs have fewer than eight roof samples. They stay provisional,
as do the previous survey conflicts. All prior P and B grades remain.
The city now has 126 Photographically Matched, 1,696 Recognisable,
3,149 Approximate and seven Suspect. Of 3,156 outstanding
IDs, 1,247 have a provisional decision in this series. The
other 1,909 include the seven Suspect sites. All 125 tests passed,
58 transfer files verified and no trees were removed.

Offscreen panning measurements in milliseconds, with local memory in MB.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 6.13 | 6.30 | 8.33 | 8.34 | 4688 |
| High Street | 6.71 | 6.89 | 8.33 | 8.34 | 4720 |
| Aerial | 12.60 | 12.85 | 13.36 | 14.88 | 4746 |

### SurveyCityPass13

The reopened level has 2,664 camera pairs, covering 2,659 IDs and
five wider views. We added 324 properties and recaptured both sides
of 11 earlier views. The local review12.html retains the earlier pairs.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| St Andrews Road | 19 | 12 | 7 |
| Peartree | 37 | 21 | 16 |
| Wharncliffe | 17 | 13 | 4 |
| St Mary Street | 45 | 20 | 25 |
| St Mary's Road | 46 | 9 | 37 |
| Oxford Street | 43 | 40 | 3 |
| Latimer Street | 20 | 15 | 5 |
| Joiners Mews | 16 | 12 | 4 |
| Ashburnham Close | 12 | 9 | 3 |
| Longmore Crescent | 13 | 7 | 6 |
| Swift Gardens | 17 | 4 | 13 |
| Thornycroft | 11 | 7 | 4 |
| Archery | 13 | 7 | 6 |
| Vosper | 15 | 14 | 1 |

The new groups account for 190 promotions, with 9
more from the earlier groups. The city now has 126 Photographically
Matched, 1,895 Recognisable, 2,950 Approximate and seven
Suspect. Of 2,957 outstanding IDs, 1,372 have a provisional
decision in this series and 1,585 are still awaiting a first city pass.
No prior P or B was downgraded.

At Joiners Mews the new two-storey houses have paired entries and
perforated store fronts. Four still lack sufficient frontage evidence.
The 1A Longmore Crescent sale fixes the corner previously labelled
1a Church Road. No. 30 Hewitts Road now has its own frame colour.
The return at 39 Mandela Way shows both diamond lights beside
the drive. The neighbouring blue garage at 40 no longer abuts it.

Confirmed issues include stepped drive surfaces on Longmore Crescent
and Ashburnham Close, a misaligned roof at C4093, and the stock
terrain ending in view at C3828, about eight metres from the eastern
limit. The same edge is present in the parent. C4959 also looks
out of bounds. A grass strip breaks the paving at C4891 and C4943. Eight
photographed Swift Gardens fronts need another pass. C0032 and
C4017 have fewer than eight valid samples. At C4267 nine of the 23
survey hits differ by over three metres.

The final 3,336 triangles of SM_CF_Trim_10 were replaced in this
checkpoint. The exporter now records a fully depleted parent mesh
in retired.json. The importer removes only that actor from the child.
The inventory check compares its full label, material and count with
the parent and verifies every remaining and new surface after reopen.

Offscreen panning measurements in milliseconds, with local memory in MB.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 6.07 | 6.30 | 8.33 | 8.34 | 4736 |
| HighStreet | 6.52 | 6.87 | 8.33 | 8.34 | 4768 |
| Aerial | 12.61 | 12.98 | 13.45 | 14.79 | 4794 |

### SurveyCityPass14

The reopened level covers 2,894 IDs in 2,899 paired views. There are
235 new IDs, 14 changed camera pairs and five supplementary views.
Edith Haisman Close includes a relocated study for C4616. The local
review13.html keeps the previous camera pairs.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Albert Road North and adjoining yards | 19 | 7 | 12 |
| Argyle Road | 9 | 5 | 4 |
| Bloomsbury Walk | 8 | 3 | 5 |
| Captains Place | 6 | 2 | 4 |
| Commercial Road | 3 | 2 | 1 |
| Commercial Road east | 7 | 7 | 0 |
| Cossack Green | 18 | 7 | 11 |
| Edith Haisman Close | 16 | 5 | 11 |
| Enfield Grove | 15 | 2 | 13 |
| Hazel Road | 23 | 6 | 17 |
| Hill Street | 11 | 0 | 11 |
| John Street | 20 | 7 | 13 |
| Mirabella Close | 10 | 6 | 4 |
| Osterly Road | 4 | 3 | 1 |
| Paget Street | 1 | 1 | 0 |
| Peartree Close | 9 | 5 | 4 |
| Queen's Terrace | 13 | 12 | 1 |
| Radcliffe Road | 18 | 5 | 13 |
| Wharf Road | 26 | 4 | 22 |

Across the whole map the count is 126 Photographically Matched,
1,997 Recognisable, 2,849 Approximate and six Suspect.
The net gain is 102 Recognisable, including a parking site.
Of 2,855 unresolved IDs, 1,505 have provisional city-pass
studies and 1,350 await a first study in this series.

C2819 retains the source ID for a site on Paget Street. The assumed
six-metre building was absent in the May 2025 overhead view, in all
158 EA samples and in both October 2026 OS OpenMap Local building
layers. The nearest mapped building was 8.18 metres away. The new
parking surface has a median absolute height difference of 0.056 m.
The driving grid changed 970 solid cells to parking on this footprint.
No terrain height changed. The bay count is an estimate.

At Ashburnham Close the C4093 roof projection is gone and the revised
drives follow the ground. C4093 still needs a photograph. Cossack Green
now has individually coloured fronts, split canopies and raised beds.
C3546, C3625 and C3635 each have fewer than eight roof samples.
The two-storey bays at 1 and 2 Enfield Grove need narrower glazing.
The Griffon Hoverwork slipway remains filled in by the quay surface.
A tree partly hides the tower at Papillon. C4949 still needs its gabled
canopy. The approach to the Mayflower Theatre has an intrusive road
divider in the captured view. The citywide pin and comparison gallery
passed validation with 127 tests passing and no P or B regressions.

Offscreen panning measurements in milliseconds, with local memory in MB.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 6.10 | 6.42 | 8.33 | 8.34 | 4773 |
| HighStreet | 6.52 | 7.04 | 8.33 | 8.34 | 4805 |
| Aerial | 12.70 | 13.04 | 13.41 | 14.71 | 4833 |

### SurveyCityPass15

The reopened level covers 3,122 IDs in 3,127 paired views. The table
counts 228 new studies plus C4252, reassigned to St Matthews Close.
Seven cameras changed. review14.html keeps their earlier pairs.
Parker House had a UV reversal on its fine lettering after export.
A 3 mm shift to the sign detail cleared the check on the next build.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Andersons Road | 13 | 3 | 10 |
| Bourne Road | 10 | 3 | 7 |
| Centenary Quay | 23 | 10 | 13 |
| Swift Road church and hall | 2 | 2 | 0 |
| The Colonnade | 9 | 6 | 3 |
| Commercial Road west | 3 | 3 | 0 |
| Winton Street and Craven Street | 27 | 17 | 10 |
| Mountbatten Retail Park | 4 | 4 | 0 |
| Garnock Road and corner | 11 | 5 | 6 |
| Golden Grove flats | 13 | 7 | 6 |
| Holland Road | 12 | 3 | 9 |
| Clifford Street and St Matthews Close | 19 | 6 | 13 |
| The Osborne | 1 | 1 | 0 |
| West Quay Retail Park | 12 | 8 | 4 |
| Shirley Road | 18 | 4 | 14 |
| Tintern Grove | 15 | 5 | 10 |
| James Street, Golden Grove and Josian Walk | 37 | 7 | 30 |

Across the whole map the count is 126 Photographically Matched,
2,117 Recognisable, 2,729 Approximate and six Suspect.
The net gain is 120 Recognisable. Of 2,735 unresolved IDs,
1,613 have provisional city-pass studies and 1,122 await a first
study in this series. 17 homes passed a second measured roof check and
individual review against street photographs. See the [flight record](survey/README.md).
Retain both checks. The original raster was sparse on these plots.

At Golden Grove, three red galleries distinguish the No.74 court from
the pale decks farther north. The grounds lack mature planting and
parking detail. C3809 is obstructed by a lamp. C3663, C3742 and C3794
need new stair lights and higher framing. The conversion windows and
garage pairs on Winton and Craven streets are visible. The small dishes
are angular and the entrances shallow. At St Matthews Close two angles
are obstructed by a tree. Derby Road still needs the green band at C4340,
the tile brow at C4453 and a narrower high light at C4712.

Vantage Tower remains provisional. The revised facade is visible, but
the top reaches 89.71 m ODN and the May 2024 point cloud clusters around
83.94 m at the upper roof. The Andersons Road stair joints also need
correction. The city pin and comparison gallery passed verification,
with 130 tests passing and no P or B regressions.

Offscreen panning measurements in milliseconds, with local memory in MB.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 6.00 | 6.43 | 8.33 | 8.34 | 4782 |
| HighStreet | 6.52 | 7.05 | 8.33 | 8.34 | 4782 |
| Aerial | 12.64 | 13.10 | 13.57 | 14.72 | 4808 |

### SurveyCityPass16

The reopened level covers 3,220 IDs in 3,225 paired views. This table
counts 98 new studies plus C1171, reassigned to the corner at Garnock
Road. There are 22 retakes. review15.html preserves the earlier pairs.
The West Park lift enclosures now request an explicit paint material.
Their inherited material name stopped the first export.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Belvidere | 13 | 4 | 9 |
| Glenmore Centre | 1 | 1 | 0 |
| Howell Close | 21 | 1 | 20 |
| Marine Parade | 22 | 11 | 11 |
| Mayflower Halls | 2 | 2 | 0 |
| Millbank Street | 1 | 1 | 0 |
| Millbank yard | 1 | 0 | 1 |
| Northam Road filling station | 1 | 1 | 0 |
| Northam Community Centre | 1 | 0 | 1 |
| 10 Obelisk Road | 1 | 1 | 0 |
| Peel Street | 2 | 2 | 0 |
| Polystar parcels | 7 | 0 | 7 |
| Southampton Central | 4 | 3 | 1 |
| Roynon and adjoining premises | 3 | 2 | 1 |
| Southbrook and railway stores | 15 | 9 | 6 |
| West Park | 4 | 4 | 0 |

The city now has 126 Photographically Matched, 2,192 Recognisable,
2,655 Approximate and five Suspect. The net gain is 75
Recognisable, 42 in the table and 33 in earlier groups.
Of the 2,660 unresolved IDs, 1,636 have provisional city-pass studies.
Another 1,024 await a first study in this series. The total using the
denser second roof check is 23.

* Southampton Central C3958 now has the white station entrance,
  canopy rods, ochre trim, station lettering, steps and rails.
  The upper window band appears too tall and notices lack graphics.
* At Obelisk Road the former store has arched windows, shutters and a
  stepped parapet. The eastern frontage C1123 remains uncertain. At
  C1071 the measured low annex is opposite the one in the listing.
* Both stepped stair heads at Winton Street are now visible. C3921
  remains obstructed by a tree. C3809 needs a less cropped photo.
  The Golden Grove gallery end is clear but its approach has too much
  paving. The Andersons Road stair caps no longer spike.
* Vantage Tower now matches the 83.94 m ODN upper roof. Keep C1031
  provisional given the mix of deck, roof and construction returns.
  C3448 at Marine Parade changes from Suspect to Approximate. The low
  container matches the independent March 2022 and May 2024 heights.
  Its current appearance lacks confirmation. See [survey history](survey/README.md).
* Millbank and Peel Street collision updates follow the changed yard
  and warehouse footprints. Tests check that roads and heights survive.
  Review historic Polystar parcels separately from the successor store.
* Northam School C4887 has trim projecting through the gable. The
  filling station C4929 needs a hard surface under the canopy.

The scope check, comparison gallery and 134 tests passed. The survey
reader now resolves its default input when invoked, so changing the
configured path also changes the file checked against the pinned hash. No prior
Photographically Matched or Recognisable ID lost its grade.

Offscreen panning measurements in milliseconds, with local memory in MB.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 6.10 | 6.51 | 8.33 | 8.34 | 4797 |
| HighStreet | 6.85 | 7.40 | 8.33 | 8.34 | 4797 |
| Aerial | 13.11 | 13.41 | 13.84 | 16.64 | 4822 |

### SurveyCityPass17

The reopened map covers 3,300 properties and 3,305 paired views. The
table covers the 80 new records. Nine earlier cameras were retaken.
The earlier gallery is archived locally in review16.html. This was a
review build only. Keep the driving shortcuts on Pass 16 pending
another check of the Obelisk garage.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Canal House | 1 | 1 | 0 |
| East Street shops | 5 | 5 | 0 |
| Marsh Lane and Deanery | 13 | 8 | 5 |
| Obelisk yards | 12 | 0 | 12 |
| Former yards | 2 | 0 | 2 |
| Orchard Lane and King Street | 9 | 7 | 2 |
| Saxongate and Bernard Street | 3 | 3 | 0 |
| Westcliff Mews | 9 | 0 | 9 |
| Casita Park | 2 | 2 | 0 |
| Cable Street | 5 | 2 | 3 |
| Engineers | 1 | 1 | 0 |
| Lumpy Lane | 3 | 2 | 1 |
| Kingsland Market | 2 | 1 | 1 |
| St Mary's Place | 3 | 3 | 0 |
| Bakers | 5 | 4 | 1 |
| James Street | 3 | 2 | 1 |
| Wilson Street | 2 | 0 | 2 |

The city now has 126 Photographically Matched, 2,240 Recognisable,
2,612 Approximate and zero Suspect. The net gain is 48
Recognisable, 41 in the table and 7 in earlier groups.
Of the 2,612 unresolved IDs, 1,668 have provisional city-pass studies.
Another 944 await a first study in this series. The total using the
denser second roof check is 23.

* The five former Suspect IDs have explicit evidence. C2885, C3411 and
  C3419 use photographs and the later [flights](survey/README.md).
  The original grid shows these sites before construction. C1087 and
  C3182 are open ground. Their surface treatment remains unconfirmed.
  Removing these false volumes releases 265 drive cells.
* The East Street corner now shows the former Anchor gable, two shop
  signs, bollards, white parapet and roller grille. In the Orchard Lane
  group the banded masonry, red recessed loggias and service screens are
  visible. Trees still mask C2361 and C2393.
* At C1185 garage boards project beyond the verge despite a passing
  height comparison. C3223 clips the neighbour. C3398 is still partly
  hidden. These remain Approximate. Neither facade identity nor
  unobstructed camera framing can be inferred from roof checks alone.

The scope check, comparison gallery and 135 tests passed. No prior
Photographically Matched or Recognisable ID lost its grade.

Offscreen panning measurements in milliseconds, with local memory in MB.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.81 | 6.43 | 8.33 | 8.34 | 4810 |
| HighStreet | 6.42 | 7.08 | 8.33 | 8.34 | 4810 |
| Aerial | 12.31 | 12.83 | 13.23 | 14.14 | 4836 |

### SurveyCityPass18

The reopened map covers 3,395 properties and 3,400 paired views. The
table covers the 95 new records. Eight earlier cameras were retaken.
The earlier gallery is archived locally in review17.html. The two
corrected gables were checked against the Pass 17 captures and against
the parent. This installation replaces Pass 16 on both local shortcuts.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Braeside | 2 | 1 | 1 |
| Carnival House | 1 | 1 | 0 |
| Eastgate and High Street | 8 | 3 | 5 |
| Garden stores | 17 | 3 | 14 |
| IKEA and car park | 2 | 1 | 1 |
| Novotel | 1 | 1 | 0 |
| Orchard Place | 10 | 4 | 6 |
| Surrey Road yards | 3 | 1 | 2 |
| Swift Road plots | 25 | 2 | 23 |
| Tower House | 6 | 3 | 3 |
| Unilife 119 | 3 | 0 | 3 |
| voco | 1 | 1 | 0 |
| West Quay retail park | 6 | 5 | 1 |
| West Quay service yards | 9 | 7 | 2 |
| Wyndham Court | 1 | 1 | 0 |

The city now has 126 Photographically Matched, 2,277 Recognisable,
2,575 Approximate and zero Suspect. The net gain is 37
Recognisable, 34 in the table and 3 in earlier groups.
Of the 2,575 unresolved IDs, 1,726 have provisional city-pass studies.
Another 849 await a first study in this series. The total using the
denser second roof check is 24.

* C1185 now has boards cut to the slope on both sides of the hatch.
  C4715 retains the previously verified workshop profile with the sign
  inside both rakes. C2361 and C2393 have clear views of the upper floors.
* The new West Quay studies include the signed Carnival House atrium,
  hotel approaches, plant, retail signs and services. C3307 needs heavier
  lettering. A tree still screens the spiral ramps at C3147. C3447 shows
  an inherited inland depression in front of the plant. The entrance at
  voco is partly hidden. C3398 misses the photographed gable.
* The drive grid now respects the voco drop-off and its piers, the Eastgate
  arch and wing, and the revised plots in Woolston. The replacement at
  119 High Street closes 847 former road cells within the new wings only.
  Height data and traffic surfaces outside the replacement are unchanged.
  All three wings remain Approximate.
* Use `-FirstCameras C1185_C4715` on the build command below to capture
  critical views first. The review still requires every camera and a
  matching parent before issuing the audit.

The scope check, comparison gallery and 138 tests passed. No prior
Photographically Matched or Recognisable ID lost its grade.

Offscreen panning measurements in milliseconds, with local memory in MB.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.92 | 6.55 | 8.33 | 8.35 | 4858 |
| HighStreet | 6.50 | 7.15 | 8.33 | 8.34 | 4890 |
| Aerial | 12.39 | 12.88 | 13.30 | 13.91 | 4917 |

### SurveyCityPass19

The reopened map covers 3,495 properties and 3,500 paired views. The
table covers the 100 new records. We retook 40 earlier camera pairs
and checked 147 priority views including altered buildings with unchanged
cameras. The previous comparison is archived locally in review18.html.
The local driving and audit shortcuts now point to Pass 19.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Argyle and Northbrook ends | 8 | 2 | 6 |
| Craven Walk | 5 | 5 | 0 |
| City and Ocean cruise terminals | 2 | 2 | 0 |
| Fleming Court | 4 | 1 | 3 |
| Grand Harbour | 1 | 0 | 1 |
| Broad Green and yards | 14 | 3 | 11 |
| High Street and Castle | 11 | 2 | 9 |
| Horizon Cruise Terminal | 1 | 0 | 1 |
| Lower Canal Walk | 5 | 4 | 1 |
| Market Place and Town Quay | 9 | 1 | 8 |
| Mullen Close | 8 | 1 | 7 |
| Pear Tree Green URC | 2 | 0 | 2 |
| Saxon Road | 7 | 1 | 6 |
| School Place | 7 | 4 | 3 |
| Shamrock Road | 8 | 0 | 8 |
| Winton Court | 8 | 0 | 8 |

The city now has 126 Photographically Matched, 2,324 Recognisable,
2,528 Approximate and zero Suspect. The net gain is 47
Recognisable, 26 in the table and 21 in earlier groups.
Of the 2,528 unresolved IDs, 1,779 have provisional city-pass studies.
Another 749 await a first study in this series. The total using the
denser second roof check is 24.

* Ocean C0378 and City C2464 have distinct roof profiles, entrances and
  quayside walls. The boarding bridges, crane and quay dressing are still
  incomplete. C2367 retains an obstructed lobby and opaque podium. The
  grass bank at C3035 cuts across the drop-off. Neither passed. The earlier
  survey predates Horizon and cannot validate its new roof independently.
* C3147 now shows the parking ramps. C3307 has the heavier shop lettering.
  C3447 retains a low verge with modelled banks and reeds. C3456 has a
  two-level louvre bank. Craven Walk still needs better lawn coverage.
* Restored the passage at C1533 and the set-down lanes beneath Horizon
  while retaining structural posts. Yard and court changes are checked
  against the fixed driving parent. The elevation grid is unchanged.
* C1330 had an obsolete Bowling Green House treatment removed in OldPort03.
  Skip the already removed frontage only in that history. The original
  triangle multiset still has to match exactly. Restrict the old rollback
  to the waterfront audit too, so that the new Monument Court model goes
  through the same evidence checks as every other city building.
* For a blocked view, run the sightline tool below, inspect the proposed
  pose and update its study before recapturing both maps. The tool checks
  plan intersections and tree proximity. It cannot establish identity.

```powershell
& .venv/Scripts/python.exe scripts/audit/city_sightlines.py SurveyCityPass19 C4239 --out runs/citypass/suggested.json
```

The scope check, comparison gallery and 140 tests passed. No prior
Photographically Matched or Recognisable ID lost its grade.

Offscreen panning measurements in milliseconds, with local memory in MB.
Repeated both maps with the separate live editor limited to 6 fps after
observing severe GPU contention during the first parent run. The profiled
editor had no such cap. These are editor measurements.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 6.04 | 6.57 | 8.33 | 10.77 | 4800 |
| HighStreet | 6.54 | 7.24 | 8.33 | 12.13 | 4832 |
| Aerial | 12.39 | 13.03 | 13.51 | 28.39 | 4857 |

### SurveyCityPass20

The saved and reopened map covers 3,593 properties and 3,598 camera pairs.
The table shows 98 first studies. We retook 36 earlier pairs and checked
11 additional revisions with the same camera. The previous gallery remains
available locally in review19.html.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| St Alban's Road | 7 | 1 | 6 |
| Bugle Street mews | 9 | 6 | 3 |
| Compass | 5 | 3 | 2 |
| East Park Terrace | 5 | 3 | 2 |
| Itchen works | 7 | 0 | 7 |
| Florence and Longmore | 13 | 0 | 13 |
| Northam works | 8 | 3 | 5 |
| Ocean Gate | 7 | 1 | 6 |
| Old School | 2 | 2 | 0 |
| Red Jet | 2 | 1 | 1 |
| Sholing | 7 | 2 | 5 |
| St Mary campus | 8 | 4 | 4 |
| Tankerville | 5 | 1 | 4 |
| Westgate mews | 5 | 2 | 3 |
| Winkle Court | 8 | 1 | 7 |

City totals are 126 Photographically Matched, 2,382 Recognisable,
2,470 Approximate and zero Suspect. Of 58 additional
Recognisable IDs, 30 are first studies and 28 are
revisions. The remaining 2,470 include 1,819 provisional studies
and 651 buildings outside the active series. The denser second survey
supports 24 decisions across the series.

* C4106 Portmere, C1074 Ocean Gate and C2367 Grand Harbour now read
  clearly against their sources. C3359 still shows a clipped dock wall.
  C3374 has different structures in the two surveys. C3323 has an unsupported
  run of dentils, C2467 is screened and C4307 is below a surface.
* Lowered the pre-terminal hump at Horizon on 11 surveyed grid nodes.
  Correct the same points and the interpolated triangles in copies of
  eight terrain, grass, asphalt and paving batches. The road codes and
  XY coordinates stay fixed at the terminal. C3035 retains a raised
  strip from an overlapping stone layer and remains Approximate.
* The importer allows a missing colour channel on the inherited paving
  mesh only when its only source colour is white. The other vertex
  colour checks still apply. Regression tests cover the survey offsets
  and driving footprints at Northam, Itchen, Florence and Mayflower.

The scope check, gallery and 142 tests passed. No earlier Recognisable
or Photographically Matched ID lost its grade.

Offscreen panning timings in ms, local memory in MB. The separate live
editor was limited to 6 fps during profiling. The benchmark editor was
uncapped. The parent was profiled again immediately before this map.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 6.00 | 6.51 | 8.33 | 10.27 | 4861 |
| HighStreet | 6.49 | 7.15 | 8.33 | 11.64 | 4893 |
| Aerial | 12.43 | 12.90 | 13.40 | 27.41 | 4919 |

### SurveyCityPass21

The saved and reopened map covers 3,721 properties and 3,726 camera pairs.
The table shows the 128 first studies. We also retook 16 earlier pairs and
reviewed two more earlier properties from their existing cameras. The
previous gallery remains available locally in review20.html.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Merlin Quay and Hazel Road | 5 | 1 | 4 |
| Willments and Spitfire Quay | 16 | 2 | 14 |
| Keswick | 3 | 3 | 0 |
| Central | 18 | 16 | 2 |
| Chapel Quay | 10 | 10 | 0 |
| Briton Street flats | 5 | 4 | 1 |
| West Briton Street | 2 | 2 | 0 |
| Brunswick | 4 | 2 | 2 |
| Oxford mews | 6 | 0 | 6 |
| Endle Street | 14 | 14 | 0 |
| Cross House | 1 | 0 | 1 |
| Hewitts | 6 | 1 | 5 |
| Maryfield | 10 | 3 | 7 |
| St Mark's | 6 | 0 | 6 |
| Cross Road | 6 | 4 | 2 |
| Terminus Terrace | 7 | 5 | 2 |
| College Row | 7 | 2 | 5 |
| St Mary's and Pear Tree churches | 2 | 1 | 1 |

City totals are 126 Photographically Matched, 2,466 Recognisable,
2,386 Approximate and zero Suspect. Of 84 additional
Recognisable IDs, 70 are first studies and 14 are
revisions. The remaining 2,386 include 1,863 provisional studies
and 523 buildings outside the active series. The denser second survey
supports 24 decisions across the series.

* The return at C3359 now exposes the loading door, cooler bank and
  SIVA panel. C3323 no longer carries the floating course across the
  window heads. C4307 and C3081 now have usable camera positions.
  Keep C2467 behind the trees and C3189 behind foliage provisional.
  The east face at the junction of C1717 and C1739 needs continuation.
* Keep the authored church meshes. At C3235 the original tower, spire
  and transepts are present. C3376 retains a tree over the west lights
  and needs more clearance around the apparent paving edge. The memorial
  positions are illustrative. C2372 has only five canopy hits.
* C3035 corrects 90 surviving stone corners on the drop-off strip. The
  earlier height observations still predate the terminal. The drive grid
  changes 3,701 half-metre cells at other sites, opening 2,592 and closing
  1,109. The 31 existing solid cells along Friary House are counted once.
  No change to traffic codes or terrain height from Pass 20.
* C1807 lost two triangles on the first import. A narrow clip at Briton
  House collapsed after conversion to float32 centimetres. Correct the cut
  at source and fail the export on a collapsed triangle with its ID and
  material. The rejected map was excluded from the review.
* The installer counts the selected map's own views. On this 24 GB card
  the optional `-LargeGeometryPool` switch reserves a 3,072 MB resident
  ray-tracing geometry pool on the driving shortcut. This suppresses a
  capacity warning seen in the original 1,536 MB configuration. It does
  not change the project, live editor or profile commands.

The scope check, gallery, 146 tests and 16 installed drive checks passed. No earlier Recognisable
or Photographically Matched ID lost its grade.

Offscreen panning timings in ms, local memory in MB. The separate live
editor was limited to 6 fps during profiling. The benchmark editor was
uncapped. The parent was profiled again immediately before this map.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.94 | 6.65 | 8.33 | 8.34 | 4853 |
| HighStreet | 6.48 | 7.33 | 8.33 | 8.82 | 4885 |
| Aerial | 12.37 | 13.02 | 13.51 | 22.75 | 4912 |

### SurveyCityPass22

The saved and reopened map covers 3,849 properties and 3,854 camera pairs.
The table shows the 128 first studies. We also retook 16 earlier pairs and
reviewed two more earlier properties from their existing cameras. The
previous gallery remains available locally in review21.html.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Engine Rooms and neighbour | 3 | 1 | 2 |
| Ocean House and Chapel Quay | 2 | 1 | 1 |
| Woolston halls | 3 | 3 | 0 |
| Church Mews | 2 | 1 | 1 |
| Challis Court | 1 | 0 | 1 |
| Lake and Weston Grove roads | 7 | 0 | 7 |
| Longmore Crescent | 6 | 0 | 6 |
| Tranby and Poole roads | 10 | 0 | 10 |
| Capital House and Evans Street | 4 | 3 | 1 |
| Hoglands Park | 1 | 0 | 1 |
| New Road | 2 | 2 | 0 |
| Bugle and French streets | 3 | 1 | 2 |
| Town Quay | 3 | 1 | 2 |
| Porters Lane | 2 | 0 | 2 |
| High Street shops | 5 | 2 | 3 |
| South Front and Cossack Green | 2 | 2 | 0 |
| West Quay workshops | 12 | 0 | 12 |
| Upper Bugle Street | 2 | 2 | 0 |
| College Road and Cheddar Close | 5 | 5 | 0 |
| Blue Anchor Lane | 2 | 1 | 1 |
| Woolston interchange | 2 | 2 | 0 |
| Coleman Street and surrounds | 10 | 8 | 2 |
| Commercial Road | 3 | 2 | 1 |
| Woolston corners | 4 | 0 | 4 |
| St Michael's Square | 4 | 2 | 2 |
| St Michael's Street | 5 | 4 | 1 |
| Clifford Street | 5 | 2 | 3 |
| Cement Terrace | 2 | 2 | 0 |
| Millbrook Road East and Hill Lane | 6 | 4 | 2 |
| Ascupart and Cook streets | 3 | 3 | 0 |
| Maddison Street | 5 | 5 | 0 |
| Castle Lane | 2 | 2 | 0 |

City totals are 126 Photographically Matched, 2,533 Recognisable,
2,319 Approximate and zero Suspect. Of 67 additional
Recognisable IDs, 61 are first studies and 6 are
revisions. The remaining 2,319 include 1,924 provisional studies
and 395 buildings outside the active series. The denser second survey
supports 24 decisions across the series.

* Paired tree moves at Buriton Court (C2467), Pear Tree Church
  (C3376) and the Richmond showroom (C2737) clear the main windows
  and entrance signs. Check all four trunks and their matching foliage,
  preserve scale and rotation, and verify both old and new tree pits.
  The churchyard stones are illustrative. Richmond still needs a brighter
  interior and some parked display vehicles.
* Complete the east return linking Royal Mail House and the Mail Room
  (C1717 and C1739). Retain the Oxford Street screens. Restore the
  missing unit beside Engine Rooms, including the continuous high glazing.
  The tenant pin at C2592 remains unresolved.
* At Millbrook Road East distinguish the former Wrights frontage
  behind Portman House from the Wedderburn premises. Keep dates with
  the photographs. None of the signs establishes a current tenancy.
* Commercial Point (C4671) has a legible roof silhouette and curved
  corner but only 1,176 of 1,399 legacy samples hit the revised shape.
  Preserve the parking area and report the full shortfall. C1759 replaces
  older west detail and still misses 38 of 170 samples. At C3040 the
  primary test has 26 errors above 3 m in 78 samples. A proposed shifted
  outline has no independent validation. All three remain Approximate.
* C3939, C3952 and C3960 need pavement and doorway checks at the
  railway cutting. Windows and loading doors in the plan-only service
  ranges are hypotheses. The grid opens 5,893 half-metre cells and
  closes 3,675 relative to Pass 21. All traffic codes and elevations agree.

The scope check, gallery, 148 tests and 16 installed drive checks passed. No earlier Recognisable
or Photographically Matched ID lost its grade.

Offscreen panning timings in ms, local memory in MB. The separate live
editor was limited to 6 fps during profiling. The benchmark editor was
uncapped. The parent was profiled again immediately before this map.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 6.02 | 6.74 | 8.33 | 11.21 | 4897 |
| HighStreet | 6.49 | 7.34 | 8.33 | 10.82 | 4929 |
| Aerial | 12.43 | 13.06 | 13.56 | 28.19 | 4956 |

### SurveyCityPass23

The saved and reopened map covers 4,180 properties and 4,185 camera pairs.
The table counts 331 first studies. We also retook nine earlier pairs
and inspected three more at existing poses. The previous local gallery
remains available in review22.html.

| Group | Reviewed | Recognisable | Still Approximate |
| --- | ---: | ---: | ---: |
| Wharf Road and Mitchell Close | 4 | 3 | 1 |
| Old Bond Store | 2 | 2 | 0 |
| Captains Place | 4 | 3 | 1 |
| Commercial Road tenants | 3 | 0 | 3 |
| Jackmans Close | 2 | 1 | 1 |
| Dukes Keep and Marsh Lane | 2 | 2 | 0 |
| Eastern garage courts | 15 | 8 | 7 |
| Garden structures | 95 | 0 | 95 |
| Eastern docks | 6 | 2 | 4 |
| Eastern garden clearances | 22 | 0 | 22 |
| Eastern service bays | 94 | 0 | 94 |
| Elmfield | 3 | 3 | 0 |
| Garden stores | 5 | 2 | 3 |
| Victoria Road rear | 1 | 0 | 1 |
| Gatehouse Apartments | 1 | 1 | 0 |
| Supermarine Quay | 5 | 1 | 4 |
| Hill Lane | 4 | 1 | 3 |
| Johnson Street | 4 | 4 | 0 |
| King Street | 5 | 5 | 0 |
| Lime Street | 4 | 3 | 1 |
| City West | 11 | 1 | 10 |
| Olleco | 4 | 2 | 2 |
| Prive | 1 | 1 | 0 |
| Berth 101 | 3 | 1 | 2 |
| Southampton Central | 3 | 1 | 2 |
| Russell Street | 1 | 1 | 0 |
| Retail park office | 1 | 1 | 0 |
| Southern Road | 5 | 0 | 5 |
| Trafalgar Dock | 3 | 2 | 1 |
| Upton Close | 2 | 2 | 0 |
| Victoria Road shop | 1 | 1 | 0 |
| Woolston yards | 15 | 1 | 14 |

The audit records 126 Photographically Matched, 2,597 Recognisable,
2,255 Approximate and zero Suspect. Of 64 additional
Recognisable records, 55 are first studies and 9 are
revisions. The 2,255 outstanding include 2,191 active studies and
64 outside the active series.

**Orientation exception found during the next survey.** The West Quay
Retail Park fronts in this map face the inner service courts. This
invalidates reliance on eight earlier B grades until those views are
corrected and rechecked. The totals describe the recorded audit. Keep the
whole 12-unit group in the review queue, including the four C records.
See the [site plan](https://neo.completelyretail.co.uk/media/scheme/3/3286/cg_west_quay_retail_park_southampton_site_plan_2026_09_09_14_42_52.pdf).

* Elmfield C4112 and C4189 use a dated check. The older surfaces precede
  the additional storey. Compare the [panel report](https://www.southampton.gov.uk/moderngov/documents/s62124/panel%20elmfield.pdf)
  with the 2020 and March 2022 acquisitions. The old test misses heights
  by around 3 m. The May 2024 medians of 24.079 and 24.460 m ODN agree
  with 24.091 and 24.521 modelled. All 1,707 and 1,728 points hit,
  median absolute errors 0.104 and 0.098 m. The garden needs planting.
* All four Johnson Street properties passed. Commercial Point C4671
  still misses 223 of the original 1,399 samples. At C3939, C3952 and
  C3960 the new entrances, supports and bins leave terrain wedges along
  the rail cutting. Preserve the cutting when fixing the footway.
* Wyndham Court C4288 and C4296 have unresolved roof coverage. C0416
  shows grass at the dock caisson. Keep C0483 and C0468 provisional.
  The 22 east garden clearances retire 1,078 stale solid cells. Across
  the level 1,209 half-metre cells open and 792 close against Pass 22,
  with traffic codes and elevations unchanged.

The scope, gallery, 151 tests and 16 installed drive checks passed.
There were no recorded grade regressions.

Offscreen panning timings in ms, local memory in MB. The separate live
editor was limited to 6 fps during profiling. The benchmark editor was
uncapped. The parent was profiled again immediately before this map.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.92 | 6.72 | 8.33 | 8.34 | 4917 |
| HighStreet | 6.52 | 7.35 | 8.34 | 11.38 | 4917 |
| Aerial | 12.43 | 13.09 | 13.60 | 23.29 | 4942 |

### SurveyCityPass24

The reopened map has 4,234 active property studies and 4,239 pairs of
images. Four reviewers looked at 123 priority IDs against the source
material. Of the 69 revisits, 49 needed retaken camera pairs and 20
used the same poses. The previous gallery with its original views
remains available locally as review23.html.

| Group | Reviewed | First studies | New B from first studies | C to B on revisit | B retained | C held |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Swift, Gardens, commercial yards and Ocean Quay | 36 | 18 | 5 | 14 | 0 | 17 |
| Eastern terraces, Breacon House and garages | 39 | 5 | 1 | 24 | 3 | 11 |
| St Mary, Ascupart and market courts | 19 | 16 | 13 | 1 | 2 | 3 |
| West Quay, Millbrook, Britannia, school and plant | 29 | 15 | 3 | 3 | 8 | 15 |
| Total | 123 | 54 | 22 | 42 | 13 | 46 |

The recorded grades are 126 Photographically Matched, 2,661 Recognisable,
2,191 Approximate and zero Suspect. The 64 additional B grades bring
the B or better count to 2,787 of 4,978. The 2,191 outstanding consist of
2,181 active records, C2935 and C3170 awaiting their first studies and
[eight plot histories](unresolved-plots.md) where some evidence suggests
a vacant site or a different building. All eight remain in the denominator.

* **West Quay Retail Park.** All 12 shopfronts now face the car park.
  The [leasing plan](https://neo.completelyretail.co.uk/media/scheme/3/3286/cg_west_quay_retail_park_southampton_site_plan_2026_09_09_14_42_52.pdf)
  resolves orientation. Compare the [shared canopy and staggered entrances](https://docs.planning.org.uk/20250724/71/SZ6H31OZ08G00/6jo183qpsmihqyk9.pdf#page=2)
  against C3371. The eight questioned B grades were rechecked. One C
  passed. C3361, C3400 and C3440 remain C. The available photographs
  show earlier occupants. A plan cannot establish installed signage.
* **Millbrook and St Mary.** Compare [18-20 Millbrook Road East](https://assets.savills.com/properties/GB587CPA12487/18-20%20Millbrook%20Road%20East%20Southampton%20Hampshire_SO15%201HY_2018_2.pdf)
  and [the sale catalogue](https://pearsons.com/documents/catalogues/28th%20September%202022.pdf#page=16)
  with the revised brickwork, bays and commercial entrances. St Mary's
  School main range C3585 passes. The low wing C3596 lacks a direct view.
* **Survey limits.** C0483 had five primary roof hits. Ten independent
  May 2024 hits and the patio photograph support the studio. C3853 at
  the plant has 130 of 182 hits. At Ocean Quay C4220 the older raster
  has 183 of 505 errors over 3 m. The May 2024 comparison has 9,464 hits
  and a 0.031 m median. The newer data cannot resolve the dock closure
  and grass crosses the threshold. Both sites stay C.
* **Next inspections.** The C3881 sill, C0586 gable and clearance at
  C1061 need work. Review each Gainsford Road address affected by
  conflicts between mapping and house sale positions, including prior B
  records. Preserve both identifiers in subsequent evidence.

Relative to Pass 23, 1,354 half-metre cells open and 7,524 close. Traffic
and parking codes and elevations are unchanged. The scope, gallery,
164 tests and 16 installed drive checks passed with no recorded grade
regressions.

The table gives offscreen panning times in milliseconds and peak local
memory in MB. The live editor was limited to 6 fps during profiling.
The benchmark editor was uncapped. Parent and revision were timed together.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.97 | 6.82 | 8.33 | 8.53 | 4894 |
| HighStreet | 6.50 | 7.42 | 8.33 | 12.26 | 4926 |
| Aerial | 12.44 | 13.15 | 13.64 | 24.38 | 4952 |

### SurveyCityPass25

The two new rear-access studies bring the total to 4,236. Both stay
Approximate. Of 169 revisits, 123 required new camera pairs and 46
used the existing poses. All 171 priority buildings were checked in
Unreal. The complete comparison has 4,241 image pairs. The previous
gallery retains the old positions in review24.html.

| Group | Reviewed | First studies | New B from first studies | C to B on revisit | B retained | C held |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Swift, Glen, College and Ocean Quay | 58 | 0 | 0 | 36 | 0 | 22 |
| Church Road, Victoria Road, Gainsford and east streets | 53 | 0 | 0 | 40 | 7 | 6 |
| Poole Road, rear access and apartment courts | 34 | 2 | 0 | 21 | 4 | 9 |
| Obelisk, Porters Lane, Millbrook and western houses | 26 | 0 | 0 | 8 | 2 | 16 |
| Total | 171 | 2 | 0 | 105 | 13 | 53 |

The audit records 126 Photographically Matched, 2,766 Recognisable,
2,086 Approximate and zero Suspect. This makes 2,892 at B or better.
The outstanding total includes 2,078 active C grades and the
[eight plots with unresolved histories](unresolved-plots.md).

* **Poole Road.** C3134 and C3139 lost both the ground bay and the
  upper window in the first build. The canted bay case was missing
  from the revised house builder. Rejected that build, restored
  211 triangles per house and compared all 4,236 meshes. No other
  property changed. Both panes and bays are visible after reopening.
  The export now checks the depth and height of the street glass.
* **Obelisk Road.** The [Taylor Court sale photograph](https://www.rightmove.co.uk/house-prices/details/1ac5578d-bc6d-4c4d-8e94-6e69831eda36)
  confirms two central arches and a recessed wing. At 72 and 74, the
  visible entrance is on the eastern footprint. The western door
  remains an inference. At 59 the mass behind the garage still needs
  inspection. At [14 Millbrook Road East](https://media.rightmove.co.uk/property-photo/57e5b503c/760560237660096/57e5b503c6f81f0fbba9d7b82a006601.jpeg)
  the four tall south windows and the white flank are now visible.
* **Porters Lane and the docks.** Retain the broken profiles, openings
  and rough flint treatment of Water Gate Tower and Canute's Palace.
  Each has only three conventional roof hits. Both remain C. The
  Horizon frame now has twelve posts and six braces. Its original
  survey predates the roof. The normal test fails and the grade
  remains C. Ocean Quay has a clear threshold but an uncertain closure.
* **Next checks.** Recheck the assignments along 41 to 45 Bridge Road.
  Three earlier B grades there are provisional pending a new match to
  the shops at 43, 43a and 43b. Revisit the hidden sash at C3090 and
  the side window at C3210. C2552 still projects too far towards the
  pavement compared with the [southward street photograph](https://www.geograph.org.uk/photo/2247256).

Relative to Pass 24, 280 half-metre cells open and 184 close. No road
or parking codes or terrain heights change. The scope, gallery, 167 tests
and 16 installed driving checks passed.

Offscreen panning times in milliseconds and peak local memory in MB
follow. The interactive editor was closed during profiling. The benchmark
editor was uncapped.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.80 | 6.82 | 8.33 | 8.34 | 4936 |
| HighStreet | 6.43 | 7.38 | 8.33 | 8.34 | 4969 |
| Aerial | 12.31 | 13.02 | 13.47 | 14.28 | 4995 |

### SurveyCityPass26

Revisited 145 buildings with 98 new camera pairs and 47 unchanged
poses. The reopened level produced 4,241 pairs in the complete gallery.
The previous gallery retains its original views in review25.html.
The exported meshes changed for 142 of the 4,236 active records.

| Group | Reviewed | C to B | B retained | B to C | C retained |
| --- | ---: | ---: | ---: | ---: | ---: |
| College, Swift, Bryanston and nearby streets | 39 | 18 | 6 | 0 | 15 |
| Bridge, Oak, Longmore and neighbouring streets | 38 | 21 | 9 | 1 | 7 |
| Swanage, Poole, Mullen and service buildings | 43 | 10 | 16 | 0 | 17 |
| Northam, Saxon, Obelisk, Mandela and western streets | 25 | 14 | 2 | 0 | 9 |
| Total | 145 | 63 | 33 | 1 | 48 |

Of 4,978 IDs, 126 are Photographically Matched and 2,828 Recognisable.
That makes 2,954 at B or better. The 2,024 Approximate records include
2,016 active C grades and [eight unresolved plots](unresolved-plots.md).
No records are Suspect.

* **Bridge Road.** The [business address](https://perfectspud.co.uk/)
  puts Perfect Spud at No 43, C2519. The [letting particulars](https://s3-eu-west-1.amazonaws.com/agents-society-assets-files/55ca5ea4584a32760cf53dd603be11b7-wa-196258-43a-bridge-road.pdf)
  distinguish 43a. Retain both at B after correcting the assignment.
  C2501, No 41, loses its B because the previous review used the shop
  at 43 and the visible part of 41 is insufficient.
* **Northam and Saxon roads.** Match the [double coach office](https://www.rightmove.co.uk/house-prices/details/fe95531f-1e1f-4aa1-9780-af96af0174da)
  across C3978 and C3979. The black display, rail and lamp separate
  it from the red pair. Restore the [staggered entrances](https://www.rightmove.co.uk/house-prices/details/cf06dcd0-5a13-42ae-916d-a0341416d22b)
  beside the [rendered pair](https://www.rightmove.co.uk/house-prices/details/deda7574-ab88-4cf4-846e-b5d89b02942e).
  The service lane through C4092 now passes beneath the upper room.
  The opening follows [way 692992427](https://www.openstreetmap.org/way/692992427).
  The window over the passage is unverified.
* **Mandela Way.** Correct the handedness of No 27 and remove the
  speculative garage at [No 31](https://www.rightmove.co.uk/house-prices/details/a30f3fad-c280-4860-84e3-9fe1f9a2f91d).
  The neighbouring garden view confirms the stepped roofline but
  provides only partial evidence of ground floors.
* **Remaining issues.** Keep C0521 at C. The open light well at
  [17 College Road](https://www.rightmove.co.uk/house-prices/details/30f3135a-6e19-48f4-8a6c-4394c96bf450)
  leaves two of the 18 primary samples uncovered. Keep the real void.
  C4076 needs a landing that clears the bow. C3923 has a detached eave.
  C1158 has a later addition above the photographed side lobby.
  Its current side openings remain unknown.

Relative to Pass 25, 195 half-metre cells open and 595 close. Terrain
heights, roads and parking are unchanged. Scope and gallery checks,
169 tests and 16 installed driving checks passed.

Offscreen panning times in milliseconds and peak local memory in MB
follow. The parent is SurveyOldMatch06. The interactive editor was
closed during profiling and the benchmark editor was uncapped.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.87 | 6.78 | 8.33 | 8.34 | 4946 |
| HighStreet | 6.46 | 7.38 | 8.33 | 8.34 | 4979 |
| Aerial | 12.34 | 13.04 | 13.46 | 14.16 | 5004 |


### SurveyCityPass27

Revisited 159 records, including 147 changed meshes. C1302, C1465
and ten Church Road houses have revised evidence only. Retook 54 parent
views and used 105 unchanged camera poses across both checks.
The complete reopened gallery contains 4,241 pairs including controls.
The previous camera comparisons remain available in review26.html.

| Group | Reviewed | C to B | B retained | B to C | C retained |
| --- | ---: | ---: | ---: | ---: | ---: |
| Holland, Norton, Manor and neighbouring streets | 30 | 16 | 5 | 0 | 9 |
| Victoria, West and Inkerman roads and nearby streets | 24 | 18 | 3 | 0 | 3 |
| Mortimer, Peartree and Defender roads | 68 | 17 | 27 | 0 | 24 |
| Brintons, Derby and St Mary's roads | 27 | 24 | 1 | 0 | 2 |
| Church Road address recheck | 10 | 0 | 0 | 7 | 3 |
| Total | 159 | 75 | 36 | 7 | 41 |

Of 4,978 buildings, 126 are Photographically Matched and 2,896
Recognisable, giving 3,022 at B or better. None are Suspect.
The 1,956 Approximate records include 1,784 with plan evidence,
152 with direct evidence still insufficient to pass, 12 with group
evidence and [eight unresolved plots](unresolved-plots.md).

* **Address corrections.** Each of the ten [Church Road property points](https://www.doogal.co.uk/UPRN?postcode=SO19%209FS)
  from 2 through 20 even falls in a separate footprint. The [No 16
  Church Road listing](https://www.rightmove.co.uk/house-prices/details/2c1d3faf-5e29-4c11-9e28-66c57750ef1b)
  agrees. The [No 16 Swift Road listing](https://www.rightmove.co.uk/house-prices/details/e3a810b3-f2ef-4c37-9ed5-1f5c1dc8bff4)
  is south of the study boundary. Withdraw the seven B grades at C0091,
  C0105, C0110, C0119, C0130, C0144 and C0153. C0083, C0166 and C0176
  stay at C. Correct the published addresses while retaining original
  names in audit_address and the former references in swift.json.
  The meshes still need to be rebuilt against Church Road photographs.
* [Brintons and Derby roads](https://swpropertyauctions.co.uk/lot/details/153725)
  now distinguish the U Saver corner, coloured pairs, lozenge brickwork,
  diamond glazing and shared canopies. The narrow crop of the porch at
  C4458 and the pharmacy side wall at C4851 do not establish their
  entire fronts. Keep both at C. The [view of 142 and 143](https://www.onthemarket.com/details/20979818/)
  separates the two basement openings and stairs from the low church hall.
* [Lidl on Victoria Road](https://www.geograph.org.uk/photo/7305742)
  has a revised roof and service footprint. The glass is too dark in
  C1169. Keep [Woolston Library](https://www.geograph.org.uk/photo/7305745)
  at C because ten of 37 primary samples miss by more than three metres.
  The [Inkerman Road plot](https://marcoharris.co.uk/property/inkerman-road-woolston-southampton-so19/)
  beside 74 has hardstanding where C1302 used to stand. Keep that
  original ID open. Do not rebuild a vanished wing to fill the audit.
* The [Lower Mortimer court](https://www.rightmove.co.uk/house-prices/details/ef941ce9-5d0b-4770-a822-6909aca5b12b)
  has revised bays and low roofs. C2902 still lacks a complete match.
  Keep C0521 open for the real light well and C1612 for its obscured
  north face and roof disagreement.

Relative to Pass 26, 1,259 half-metre cells opened and 1,125 closed.
Of those closed, 37 are former road cells at the surveyed edges of
[Holland Road](https://www.rightmove.co.uk/house-prices/details/3740c4bb-ae0b-40d5-aa80-32542867f7c4).
The two driving lines cleared all 2,630 probes. Terrain heights are
unchanged. Scope, gallery, 171 automated tests and 16 driving checks
on the installed level passed.

Offscreen panning times in milliseconds and peak local memory in MB
follow. The parent is SurveyOldMatch06. The interactive editor was
closed during profiling and the benchmark editor was uncapped.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 5.96 | 6.84 | 8.33 | 8.34 | 4946 |
| HighStreet | 6.46 | 7.45 | 8.33 | 8.34 | 4978 |
| Aerial | 12.36 | 13.09 | 13.52 | 14.39 | 5004 |


### SurveyCityPass28

Reopened the city and checked 122 revised buildings and five
unchanged models with challenged identifications. Retook 97 parent
views. The 4,241 comparison pairs include five controls. Earlier
comparisons are preserved in review27.html.

| Group | Reviewed | C to B | B retained | B to C | C retained |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bridge Road, Oak Road and nearby streets | 24 | 20 | 0 | 0 | 4 |
| Portsmouth Road and Florence Road | 27 | 24 | 0 | 0 | 3 |
| Church, Obelisk, Swift and Peartree areas | 36 | 25 | 4 | 0 | 7 |
| St Mary Street, retail park, Northam, Mandela and Derby | 35 | 19 | 5 | 0 | 11 |
| Obelisk and Old Northam address checks | 5 | 0 | 0 | 5 | 0 |
| Total | 127 | 88 | 9 | 5 | 25 |

Of 4,978 buildings, 126 are Photographically Matched, 2,979 Recognisable
and 1,873 Approximate. This gives 3,105 at B or better with no Suspects.
There are 1,710 open plan studies, 143 open direct studies, 12 group
studies and [eight unresolved plots](unresolved-plots.md).

* Restored [153 St Mary Street](https://historicengland.org.uk/listing/the-list/list-entry/1092007)
  within the C3356 college parcel. It keeps a separate frontage and
  pitched roofs. The [Coleman Street photo](https://www.geograph.org.uk/photo/2583497)
  separates the blue return and glass corner. The [chapel at No 135](https://www.myprimitivemethodists.org.uk/content/chapels/hampshire/s-hampshire/southampton-st-mary-street-primitive-methodist-chapel)
  now has the paired windows, raised entry, circular opening and rail.
  C3498 stays open because the lower edge of the Bfluent sign disappears
  behind the black shop band. C3599 has the low chip shop between
  [China Wok and Bigland](https://www.sluurpy.co.uk/southampton/restaurant/1664007/china-wok).
* The [Smyths drawings and photos](https://planningpublicaccess.southampton.gov.uk/online-applications/applicationDetails.do?activeTab=documents&keyVal=SZT5J9OZ08G00)
  and [window announcement](https://newsquest.newsprints.co.uk/2025/40383242-smyths-west-quay-retail-park-image-cristiano-magaglio-604127368-nqsouthampton-cm-18-sep-2025-smyths/)
  support C3440. Its lettering is simplified. The [Bensons design](https://planningpublicaccess.southampton.gov.uk/online-applications/applicationDetails.do?activeTab=documents&keyVal=TK2ENNOZHHZ00)
  and [Unit 9 drawing](https://planningpublicaccess.southampton.gov.uk/online-applications/applicationDetails.do?activeTab=documents&keyVal=SRMOGVOZIET00)
  help position the signs and entrances. C3400 and C3361 need views of the installed work.
* Use the number plate, neighbouring ends and floor plan for
  [16 Mandela Way](https://www.rightmove.co.uk/properties/88888059).
  Its listing pin falls on the wrong row. Five distinct garage gables
  are visible at the bend. Hold C4732 because its May sample count
  falls short of the required density. [Ocean Blue](https://restaurantguru.com/Ocean-Blue-Fish-and-Chips-Southampton)
  and [the house past the canopy on Derby Road](https://www.rightmove.co.uk/house-prices/details/d7c8b5c2-2662-41bd-bc41-1f94974c1e26)
  pass using the independent May 2024 roof check at C1800 and C4954.
  The note at C3544 now records all 42 fixed samples.
* Withdraw C1198 after comparing [the corner photograph](https://www.geograph.org.uk/photo/1740606)
  with page 14 of the [design statement for Mirabella Close](https://planningpublicaccess.southampton.gov.uk/online-applications/applicationDetails.do?activeTab=documents&keyVal=NA4SW4OZGBJ00).
  The dormer pair is wrong. The [block plan for 82 Northam Road](https://planningpublicaccess.southampton.gov.uk/online-applications/applicationDetails.do?activeTab=documents&keyVal=TANGCZOZ0KD00)
  places the [Alfred Arms](https://camra.org.uk/pubs/alfred-arms-southampton-189370)
  west of the Arcade. Count back through 80 and 78 from the pub to
  the double frontage of [74 and 76](https://www.thedeskcentre.co.uk/contact_us.html).
  Withdraw C4004, C4005, C4006 and C4031. Retain their prior evidence
  in northam.json. These five models still need work in the next build.

The drive grid opened 203 half-metre cells and closed 1,070 relative to
Pass 27. No road centres or elevation samples changed. A footprint at
C0381 clips the corner of one road cell by less than 0.001 square metre.
All 174 tests, 16 installed driving checks and gallery and scope checks
passed. Offscreen panning times below are in milliseconds and peak local
memory in MB. The parent is SurveyOldMatch06.

| View | Parent GPU | New GPU | Median frame | 95th percentile | Peak local MB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hexham | 6.00 | 6.83 | 8.33 | 8.44 | 4953 |
| HighStreet | 6.47 | 7.46 | 8.33 | 8.34 | 4985 |
| Aerial | 12.32 | 13.05 | 13.51 | 14.29 | 5010 |


## Rebuild

Run from the repository root with the parent study and earlier raw export
batches present. See [Old Town](../old-match/README.md) for prerequisites.
Use the source revision of the desired checkpoint. Each subsequent revision
rebuilds all active modules against the same parent. Work in progress stays
out of active.txt. Match a module named city_example.py to example.json.
Only add it to the active list after its evidence and geometry are ready.
Use a fresh suffix for a new map. Pin once and preserve the original order.

```powershell
$py = '.venv/Scripts/python.exe'
$scope = '.agents/skills/cityforge-improve-area/scripts/scope.py'
& $py $scope --level SurveyOldMatch06 --list
& $py $scope --level SurveyOldMatch06 --bounds -10000 -10000 10000 10000 --out runs/citypass/baseline.json
$level = 'SurveyCityPass28'
& scripts/unreal/run_oldwest.ps1 -Level $level -Baseline
& scripts/unreal/run_oldwest.ps1 -Level $level
# Inspect paired PNGs, check roof exceptions and record per-ID decisions.
& $py scripts/audit/oldport_review.py $level
& $py scripts/audit/city_progress.py SurveyCityPass27 $level
& $py $scope --level $level --verify runs/citypass/baseline.json
& $py -m pytest tests/ocean -q
& scripts/unreal/run_oldwest.ps1 -Level $level -Profile
# Deploy to the local driving project after reviewing the 4,241 pairs.
$project = "$HOME/Documents/Unreal Projects/SouthamptonMap/SouthamptonMap.uproject"
& scripts/unreal/install_finish.ps1 -Level $level -Project $project -CheckDrive -UpdateShortcut -LargeGeometryPool
& scripts/unreal/photo_shortcut.ps1 -Level $level
```

Review runs/citypass/index.html and the level-specific register.csv,
city-pass.csv and verified.json under runs/citypass. The full quality
register is under runs/quality. Run city_progress.py with the previous and
current levels to produce open.csv and changed.csv next to all-buildings.csv.
Both lists keep the original camera numbers. Missing studies have a blank
reopened image. Grade changes include downgrades. A source commit is not a deployment.
Profile and verify the installed map before switching shortcuts.
