# Verify the installed parent, deploy a new level, and optionally switch the existing shortcut.
param(
    [Parameter(Mandatory)][string]$Project,
    [ValidatePattern('^Survey(Finish|Realm|Tide|Photo|Fronts|Autumn|Areas|Centre|Benchmark|Portrait|Grove|Precinct|Tower|Station|OldTown|OldPort|OldWest|OldCore|OldMatch|CityPass)[A-Za-z0-9]+$')][string]$Level='SurveyFinish03',
    [switch]$CheckDrive,
    [switch]$UpdateShortcut,
    [switch]$LargeGeometryPool
)
$ErrorActionPreference='Stop'
$repo=(Resolve-Path "$PSScriptRoot/../..").Path
$projectFile=(Resolve-Path -LiteralPath $Project).Path
$target=Split-Path $projectFile
$source="$repo/unreal/CityForge"
$maps="Content/CityForge"
$study='finish'
$expected=34
$views=20
$parents=@('SurveyVillage03','Survey03','Quay03')
if($Level -like 'SurveyPrecinct*' -or $Level -like 'SurveyTower*' -or $Level -like 'SurveyStation*' -or $Level -like 'SurveyOldTown*' -or $Level -like 'SurveyOldPort*' -or $Level -like 'SurveyOldWest*' -or $Level -like 'SurveyOldCore*' -or $Level -like 'SurveyOldMatch*' -or $Level -like 'SurveyCityPass*'){
    $study='precinct'
    $parents+=@('SurveyFinish03','SurveyRealm03','SurveyTide03','SurveyFronts01','SurveyAutumn03','SurveyAreas03','SurveyCentre10','SurveyBenchmark04','SurveyPortrait02','SurveyGrove04')
    $expected=19
    $views=24
    if($Level -like 'SurveyTower*' -or $Level -like 'SurveyStation*' -or $Level -like 'SurveyOldTown*' -or $Level -like 'SurveyOldPort*' -or $Level -like 'SurveyOldWest*' -or $Level -like 'SurveyOldCore*' -or $Level -like 'SurveyOldMatch*' -or $Level -like 'SurveyCityPass*'){
        $study='tower'
        $parents+='SurveyPrecinct03'
        $expected=9
        $views=8
        if($Level -like 'SurveyStation*' -or $Level -like 'SurveyOldTown*' -or $Level -like 'SurveyOldPort*' -or $Level -like 'SurveyOldWest*' -or $Level -like 'SurveyOldCore*' -or $Level -like 'SurveyOldMatch*' -or $Level -like 'SurveyCityPass*'){
            $study='station'
            $parents+='SurveyTower02'
            $expected=15
            if($Level -like 'SurveyOldTown*' -or $Level -like 'SurveyOldPort*' -or $Level -like 'SurveyOldWest*' -or $Level -like 'SurveyOldCore*' -or $Level -like 'SurveyOldMatch*' -or $Level -like 'SurveyCityPass*'){
                $study='oldtown'
                $parents+=@('SurveyStation06','SurveyParade01')
                if($Level -like 'SurveyOldPort*' -or $Level -like 'SurveyOldWest*' -or $Level -like 'SurveyOldCore*' -or $Level -like 'SurveyOldMatch*' -or $Level -like 'SurveyCityPass*'){
                    $study='oldport'
                    $parents+='SurveyOldTown05'
                    if($Level -like 'SurveyOldWest*' -or $Level -like 'SurveyOldCore*' -or $Level -like 'SurveyOldMatch*' -or $Level -like 'SurveyCityPass*'){
                        $study='oldwest'
                        $parents+='SurveyOldPort03'
                        if($Level -like 'SurveyOldCore*' -or $Level -like 'SurveyOldMatch*' -or $Level -like 'SurveyCityPass*'){
                            $study='oldcore'
                            $parents+='SurveyOldWest03'
                            if($Level -like 'SurveyOldMatch*' -or $Level -like 'SurveyCityPass*'){
                                $study='oldmatch'
                                $parents+='SurveyOldCore03'
                                if($Level -like 'SurveyCityPass*'){
                                    $study='citypass'
                                    $parents+='SurveyOldMatch06'
                                }
                            }
                        }
                    }
                }
                $expected=2+@((Get-Content "$repo/runs/$study/$Level/manifest.json" -Raw | ConvertFrom-Json)).Count
                # The shared camera list advances as soon as the next pass starts.
                # The reopened CityPass copy belongs to the selected map.
                $poses="$repo/runs/$study/poses.json"
                if ($study -eq 'citypass') { $poses="$repo/runs/$study/$Level/poses.json" }
                $views=@((Get-Content -LiteralPath $poses -Raw | ConvertFrom-Json)).Count
            }elseif($Level -ne 'SurveyStation04'){
                $expected=16
                $views=11
            }
        }
    }
}
if($Level -like 'SurveyGrove*'){
    $study='grove'
    $parents+=@('SurveyFinish03','SurveyRealm03','SurveyTide03','SurveyFronts01','SurveyAutumn03','SurveyAreas03','SurveyCentre10','SurveyBenchmark04','SurveyPortrait02')
    $expected=22
    $views=12
}
if($Level -like 'SurveyPortrait*'){
    $study='portrait'
    $parents+=@('SurveyFinish03','SurveyRealm03','SurveyTide03','SurveyFronts01','SurveyAutumn03','SurveyAreas03','SurveyCentre10','SurveyBenchmark04')
    $expected=16
    $views=10
}
if($Level -like 'SurveyBenchmark*'){
    $study='benchmark'
    $parents+=@('SurveyFinish03','SurveyRealm03','SurveyTide03','SurveyFronts01','SurveyAutumn03','SurveyAreas03','SurveyCentre10')
    $expected=21
    $views=5
}
if($Level -like 'SurveyCentre*'){
    $study='centre'
    $parents+=@('SurveyFinish03','SurveyRealm03','SurveyTide03','SurveyFronts01','SurveyAutumn03','SurveyAreas03')
    $expected=2+((Get-Content "$source/Saved/Centre/manifest.json" -Raw | ConvertFrom-Json).files.Count)+@((Get-Content "$source/Saved/Centre/replaced.json" -Raw | ConvertFrom-Json)).Count
    $views=246
}
if($Level -like 'SurveyAreas*'){
    $study='areas'
    $parents+=@('SurveyFinish03','SurveyRealm03','SurveyTide03','SurveyFronts01','SurveyAutumn03')
    $expected=15
    $views=38
}
if($Level -like 'SurveyAutumn*'){
    $study='autumn'
    $parents+=@('SurveyFinish03','SurveyRealm03','SurveyTide03','SurveyFronts01')
    $expected=6
    $views=27
}
if($Level -like 'SurveyPhoto*'){
    $study='photo'
    $parents+=@('SurveyFinish03','SurveyRealm03','SurveyTide03')
    $expected=2+((Get-Content "$source/Saved/Photo/manifest.json" -Raw | ConvertFrom-Json).files.Count)+@((Get-Content "$source/Saved/Photo/replaced.json" -Raw | ConvertFrom-Json)).Count
    $views=357
}
if($Level -like 'SurveyFronts*'){
    $study='fronts'
    $parents+=@('SurveyFinish03','SurveyRealm03','SurveyTide03')
    $expected=21
    $views=357
}
if($Level -like 'SurveyTide*'){
    $study='tide'
    $parents+=@('SurveyFinish03','SurveyRealm03')
    $expected=10
    $views=22
}
if($Level -like 'SurveyRealm*'){
    $study='realm'
    $parents+='SurveyFinish03'
    $expected=28
    $views=22
}
$report=Get-Content "$repo/runs/$study/$Level/verified.json" -Raw -Encoding UTF8 | ConvertFrom-Json
if ($report.level -ne $Level -or $report.views.Count -ne $views -or $report.files.Count -ne $expected){throw 'Check the material review first'}
foreach ($name in $parents) {
    foreach ($p in (Get-ChildItem "$source/$maps/$name" -File -Recurse)){
        $rel=$p.FullName.Substring($source.Length+1)
        if ((Get-FileHash -LiteralPath $p.FullName).Hash -ne (Get-FileHash -LiteralPath "$target/$rel").Hash){throw "Parent mismatch $rel"}
    }
}
$plugin='Plugins/CityForgeDrive/Binaries/Win64/UnrealEditor-CityForgeDrive.dll'
if ((Get-FileHash "$source/$plugin").Hash -ne (Get-FileHash "$target/$plugin").Hash){throw 'Drive build mismatch'}
$dest="$target/$maps/$Level"
$existing=Test-Path -LiteralPath $dest
foreach ($entry in $report.files){
    $rel=$entry.name
    if($rel -notmatch '^(?:ground\.bin|L_Survey(?:Finish|Realm|Tide|Photo|Fronts|Autumn|Areas|Centre|Benchmark|Portrait|Grove|Precinct|Tower|Station|OldTown|OldPort|OldWest|OldCore|OldMatch|CityPass)[a-zA-Z0-9]+\.umap|(?:Meshes|Materials|Textures)/[a-zA-Z0-9_]+\.uasset)$'){throw "Unexpected path $rel"}
    if ((Get-FileHash "$source/$maps/$Level/$rel").Hash -ne $entry.sha256){throw "Stale source $rel"}
    if ($existing -and (Get-FileHash "$dest/$rel").Hash -ne $entry.sha256){throw "Existing target differs $rel"}
}
if (!$existing) {
    foreach ($entry in $report.files){
        $rel=$entry.name
        [void][IO.Directory]::CreateDirectory((Split-Path "$dest/$rel"))
        [IO.File]::Copy("$source/$maps/$Level/$rel","$dest/$rel",$false)
        if ((Get-FileHash "$dest/$rel").Hash -ne $entry.sha256){throw "Transfer error $rel"}
    }
}
Write-Output "Verified $($report.files.Count) files for $Level"
if ($CheckDrive -or $UpdateShortcut) {
    $shell=New-Object -ComObject WScript.Shell
    $path=Join-Path ([Environment]::GetFolderPath('Desktop')) 'Drive Southampton.lnk'
    $link=$shell.CreateShortcut($path)
    $prefix='"'+$projectFile+'" '
    if (!$link.Arguments.StartsWith($prefix)){throw 'Unexpected target project'}
    $current=$link.Arguments.Substring($prefix.Length)
    if ($current -notmatch '^(/Game/CityForge/(SurveyVillage03|Survey(?:Finish|Realm|Tide|Photo|Fronts|Autumn|Areas|Centre|Benchmark|Portrait|Grove|Precinct|Tower|Station|Parade|OldTown|OldPort|OldWest|OldCore|OldMatch|CityPass)[A-Za-z0-9]+)/L_\2) -game '){throw 'Unexpected current shortcut'}
    $from=$Matches[1]
    $to="/Game/CityForge/$Level/L_$Level"
    $options=$link.Arguments.Replace($from,$to)
    # Opt in on high-memory hardware. The live editor, profiling runs and
    # other projects keep their settings. Preserve any larger explicit pool.
    $pool='-ini:Engine:[SystemSettings]:r.RayTracing.ResidentGeometryMemoryPoolSizeInMB='
    if ($LargeGeometryPool) {
        $pattern=[regex]::Escape($pool)+'([0-9]+)(?= |$)'
        if ($options -match $pattern) {
            if ([int]$Matches[1] -lt 3072) { $options=$options -replace $pattern,($pool+'3072') }
        } else {
            $options+=' '+$pool+'3072'
        }
    }
    $log="DriveCheck$Level.log"
    $run=Start-Process -FilePath $link.TargetPath -WorkingDirectory $link.WorkingDirectory -WindowStyle Hidden -Wait -PassThru -ArgumentList ($options+" -CFDriveCheck -AudioMixer -RenderOffscreen -Unattended -log=$log")
    $result="$target/Saved/Logs/$log"
    if ($run.ExitCode -ne 0 -or !(Select-String -Quiet -SimpleMatch $to $result) -or
        !(Select-String -Quiet 'Harbour Parade clearance=1' $result) -or
        !(Select-String -Quiet 'Drive checks passed=1' $result) -or
        (Select-String 'Drive test \d+ OK=1 ' $result).Count -ne 16 -or
        (Select-String -Quiet 'Failed to compile Material|: Error:|Fatal error' $result)){throw "Check $result"}
    Write-Output "Passed all 16 drive checks on $Level"
    if (!$UpdateShortcut -or $link.Arguments -eq $options){return}
    if ($shell.CreateShortcut($path).Arguments -ne $link.Arguments){throw 'Shortcut changed during test'}
    $backup="$repo/runs/$study/$Level/Original Drive Southampton.lnk"
    if ($from -eq $to) { $backup="$repo/runs/$study/$Level/Before Geometry Pool.lnk" }
    [IO.File]::Copy($path,$backup,$false)
    $link.Arguments=$options
    $link.Save()
    if ($shell.CreateShortcut($path).Arguments -ne $link.Arguments){throw 'Shortcut verification failed'}
    Write-Output $link.Arguments
}
