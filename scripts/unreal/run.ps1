param(
    [ValidateSet("Marina", "Southampton", "ClearDay", "StreetLife", "CityDetail", "Flight")]
    [string]$Map = "Marina",
    [switch]$Build,
    [string]$Editor = "D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
)
$ErrorActionPreference = "Stop"
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path
$project = "$repo\unreal\CityForge"
$script = "$PSScriptRoot\review.py"
$flags = switch ($Map) {
    Southampton { "-CFFull" }
    ClearDay { "-CFDay=ClearDay" }
    StreetLife { "-CFStreet -CFDay=StreetLife -CFSurvey" }
    CityDetail { "-CFStreet -CFUrban -CFDay=CityDetail" }
    Flight { $script = "$PSScriptRoot\flight.py" }
}
if ($Build) {
    if ($Map -eq "Flight") { throw "Flight is capture-only" }
    if (Test-Path "$project\Content\CityForge\$Map") { throw "Existing destination $Map" }
    $flags = "$flags -CFBuild"
}
$start = Get-Date
$arguments = @(
    ('"{0}\CityForge.uproject"' -f $project),
    ('-ExecutePythonScript="{0}"' -f $script),
    "-Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False $flags"
)
$process = Start-Process -FilePath $Editor -ArgumentList $arguments -WindowStyle Hidden -PassThru
$process.WaitForExit()
$log = Get-Item "$project\Saved\Logs\CityForge.log"
$marker = if ($Build) {
    if ($Map -eq "StreetLife") { "Street saved StreetLife" }
    elseif ($Map -eq "CityDetail") { "Urban saved CityDetail" }
    elseif ($Map -eq "ClearDay") { "CF daylight complete ClearDay" } else { "CityForge complete /Game/CityForge/$Map" }
} elseif ($Map -eq "Flight") { "CF flight complete" } else { "CF capture complete" }
if ($process.ExitCode -ne 0 -or $log.LastWriteTime -lt $start -or
    !(Select-String -LiteralPath $log.FullName -SimpleMatch $marker -Quiet)) {
    throw "Review $($log.FullName)"
}
if (!$Build) {
    $output = "$project\Saved\Review\$Map"
    $expected = switch ($Map) { Marina {3} Flight {192} StreetLife {25} CityDetail {25} default {15} }
    $images = @(Get-ChildItem "$output\*.png" | Where-Object { $_.LastWriteTime -ge $start -and $_.Length -gt 0 })
    if ($images.Count -ne $expected) { throw "Expected $expected new frames in $output" }
    Write-Output $output
}
