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
$level = 'SurveyCityPass03'
& scripts/unreal/run_oldwest.ps1 -Level $level -Baseline
& scripts/unreal/run_oldwest.ps1 -Level $level
# Inspect paired PNGs, check roof exceptions and record per-ID decisions.
& $py scripts/audit/oldport_review.py $level
& $py $scope --level $level --verify runs/citypass/baseline.json
& $py -m pytest tests/ocean -q
```

Review runs/citypass/index.html and the level-specific register.csv,
city-pass.csv and verified.json under runs/citypass. The full quality
register is under runs/quality. A source commit is not a deployment.
Profile and verify the installed map before switching shortcuts.
