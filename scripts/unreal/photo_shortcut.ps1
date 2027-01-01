# Update only the existing local Building Quality shortcut after reviewing the new map.
param([Parameter(Mandatory)][ValidatePattern('^Survey(?:Photo|Fronts|Centre|Precinct|Tower|Station|OldTown|OldPort|OldWest|OldCore|OldMatch|CityPass)[A-Za-z0-9]+$')][string]$Level)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path "$PSScriptRoot/../..").Path
$study=if($Level -like 'SurveyCityPass*'){'citypass'}elseif($Level -like 'SurveyOldMatch*'){'oldmatch'}elseif($Level -like 'SurveyOldCore*'){'oldcore'}elseif($Level -like 'SurveyOldWest*'){'oldwest'}elseif($Level -like 'SurveyOldPort*'){'oldport'}elseif($Level -like 'SurveyOldTown*'){'oldtown'}elseif($Level -like 'SurveyStation*'){'station'}elseif($Level -like 'SurveyTower*'){'tower'}elseif($Level -like 'SurveyPrecinct*'){'precinct'}elseif($Level -like 'SurveyCentre*'){'centre'}elseif($Level -like 'SurveyFronts*'){'fronts'}else{'photo'}
$folder="$repo/runs/$study/$Level"
$report=Get-Content "$folder/verified.json" -Raw -Encoding UTF8 | ConvertFrom-Json
if($study -notin @('precinct','tower','station','oldtown','oldport','oldwest','oldcore','oldmatch','citypass')){
    $review=Get-Content "$repo/runs/$study/comparison.json" -Raw -Encoding UTF8 | ConvertFrom-Json
}
if($study -in @('precinct','tower','station','oldtown','oldport','oldwest','oldcore','oldmatch','citypass')){
    $views=if($study -in @('tower','station')){8}else{24}
    $gallery="$repo/runs/$study/index.html"
    if($study -eq 'station' -and $Level -ne 'SurveyStation04'){
        $views=11
        $gallery="$repo/runs/station/fit/index.html"
    }
    if($study -in @('oldtown','oldport','oldwest','oldcore','oldmatch','citypass')){
        $posePath="$repo/runs/$study/poses.json"
        if ($study -eq 'citypass' -and (Test-Path "$folder/poses.json")){
            $posePath="$folder/poses.json"
            $expectedNames=@((Get-Content $posePath -Raw | ConvertFrom-Json).name)
            if (Compare-Object $expectedNames @($report.views.name)){throw 'Level cameras differ from verified views'}
        }
        $views=@((Get-Content $posePath -Raw | ConvertFrom-Json)).Count
    }
    $audit=Get-Content "$repo/runs/quality/$Level/audit.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($report.level -ne $Level -or $report.views.Count -ne $views -or $audit.version -ne $Level -or
        $audit.buildings.Count -ne 4978 -or $audit.overlays.$study -ne (Get-FileHash "$folder/verified.json").Hash -or
        !(Test-Path $gallery) -or ($study -notin @('station','oldtown','oldport','oldwest','oldcore','oldmatch','citypass') -and !(Test-Path "$repo/runs/precinct/photos.html"))){throw 'Verify the local landmark review first'}
}elseif($study -eq 'centre'){
    if ($report.level -ne $Level -or $report.views.Count -ne $views6 -or $review.level -ne $Level -or $review.rows.Count -ne 246){throw 'Verify the City Centre review first'}
}elseif($report.level -ne $Level -or $report.views.Count -ne 357 -or $review.level -ne $Level -or $review.records.Count -ne 324){throw 'Verify the review first'}
$path=Join-Path ([Environment]::GetFolderPath('Desktop')) 'Southampton Building Quality.lnk'
$shell=New-Object -ComObject WScript.Shell
$link=$shell.CreateShortcut($path)
$to=(Resolve-Path "$repo/runs/quality/$Level/index.html").Path
if ($link.TargetPath -eq $to){return}
$pattern='^'+[regex]::Escape($repo)+'\\runs\\quality\\(SurveyVillage03|Survey(?:Photo|Fronts|Centre|Precinct|Tower|Station|OldTown|OldPort|OldWest|OldCore|OldMatch|CityPass)[A-Za-z0-9]+)\\index\.html$'
if ($link.TargetPath -notmatch $pattern -or $link.Arguments){throw 'Unexpected quality shortcut'}
[IO.File]::Copy($path,"$folder/Original Southampton Building Quality.lnk",$false)
$link.TargetPath=$to
$link.WorkingDirectory=Split-Path $to
$link.Save()
if ($shell.CreateShortcut($path).TargetPath -ne $to){throw 'Shortcut verification failed'}
Write-Output $to
