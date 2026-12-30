# Update only the existing local Building Quality shortcut after reviewing the new map.
param([Parameter(Mandatory)][ValidatePattern('^Survey(?:Photo|Fronts|Centre|Precinct)[A-Za-z0-9]+$')][string]$Level)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path "$PSScriptRoot/../..").Path
$study=if($Level -like 'SurveyPrecinct*'){'precinct'}elseif($Level -like 'SurveyCentre*'){'centre'}elseif($Level -like 'SurveyFronts*'){'fronts'}else{'photo'}
$folder="$repo/runs/$study/$Level"
$report=Get-Content "$folder/verified.json" -Raw -Encoding UTF8 | ConvertFrom-Json
if($study -ne 'precinct'){
    $review=Get-Content "$repo/runs/$study/comparison.json" -Raw -Encoding UTF8 | ConvertFrom-Json
}
if($study -eq 'precinct'){
    $audit=Get-Content "$repo/runs/quality/$Level/audit.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($report.level -ne $Level -or $report.views.Count -ne 24 -or $audit.version -ne $Level -or
        $audit.buildings.Count -ne 4978 -or $audit.overlays.precinct -ne (Get-FileHash "$folder/verified.json").Hash -or
        !(Test-Path "$repo/runs/precinct/photos.html")){throw 'Verify the precinct review first'}
}elseif($study -eq 'centre'){
    if ($report.level -ne $Level -or $report.views.Count -ne 246 -or $review.level -ne $Level -or $review.rows.Count -ne 246){throw 'Verify the City Centre review first'}
}elseif($report.level -ne $Level -or $report.views.Count -ne 357 -or $review.level -ne $Level -or $review.records.Count -ne 324){throw 'Verify the review first'}
$path=Join-Path ([Environment]::GetFolderPath('Desktop')) 'Southampton Building Quality.lnk'
$shell=New-Object -ComObject WScript.Shell
$link=$shell.CreateShortcut($path)
$to=(Resolve-Path "$repo/runs/quality/$Level/index.html").Path
if ($link.TargetPath -eq $to){return}
$pattern='^'+[regex]::Escape($repo)+'\\runs\\quality\\(SurveyVillage03|Survey(?:Photo|Fronts|Centre|Precinct)[A-Za-z0-9]+)\\index\.html$'
if ($link.TargetPath -notmatch $pattern -or $link.Arguments){throw 'Unexpected quality shortcut'}
[IO.File]::Copy($path,"$folder/Original Southampton Building Quality.lnk",$false)
$link.TargetPath=$to
$link.WorkingDirectory=Split-Path $to
$link.Save()
if ($shell.CreateShortcut($path).TargetPath -ne $to){throw 'Shortcut verification failed'}
Write-Output $to
