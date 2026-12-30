# Run from a prepared SurveyRealm03 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyTide[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [switch]$WithFlight,
    [string]$Encoder="C:/Program Files/SteelSeries/GG/apps/moments/ffmpeg.exe",
    [switch]$Recapture
)
$ErrorActionPreference='Stop'
$base='SurveyRealm03'
function Invoke-TidePass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Study-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=tide -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log
    Write-Output "Running $Map $Mode"
    $run=Start-Process -FilePath $Editor -ArgumentList $options -WindowStyle Hidden -PassThru -Wait
    $path="unreal/CityForge/Saved/Logs/$log"
    if ($run.ExitCode -ne 0 -or !(Select-String -Quiet -SimpleMatch $Success $path) -or
        (Select-String -Quiet 'Failed to compile Material|: Error:|Fatal error' $path)){throw "Review $path"}
}
Push-Location "$PSScriptRoot/../.."
try {
    $project=(Resolve-Path 'unreal/CityForge/CityForge.uproject').Path
    $py=(Resolve-Path '.venv/Scripts/python.exe').Path
    $exists=Test-Path "unreal/CityForge/Content/CityForge/$Level"
    if ($exists -ne $Recapture.IsPresent){throw 'Use a fresh name to build or -Recapture for an existing map'}
    & $py scripts/unreal/tide_views.py
    if ($LASTEXITCODE){throw 'Missing Realm views'}
    if (!$Recapture){
        & $py scripts/unreal/tide_mask.py
        if ($LASTEXITCODE){throw 'Material bake failed'}
        & $py scripts/unreal/tide_layout.py
        if ($LASTEXITCODE){throw 'Planting layout failed'}
        & runs/street-venv/Scripts/python.exe scripts/unreal/tide_export.py
        if ($LASTEXITCODE){throw 'Plant geometry check failed'}
        Invoke-TidePass $Level tide_level build "Tide saved $Level"
    }
    Invoke-TidePass $base compare_building before 'Building capture complete'
    Invoke-TidePass $Level compare_building after 'Building capture complete'
    Invoke-TidePass $base finish_profile repeat "Finish profile complete $base"
    Invoke-TidePass $Level finish_profile street "Finish profile complete $Level"
    & $py scripts/audit/tide_review.py $Level
    if ($LASTEXITCODE){throw 'Capture verification failed'}
    & node scripts/audit/test_finish.mjs --tide
    if ($LASTEXITCODE){throw 'Browser verification failed'}
    if ($WithFlight){
        Invoke-TidePass $Level flight flight "CF flight complete"
        & "$PSScriptRoot/encode_tide.ps1" -Level $Level -Encoder $Encoder
    }
} finally { Pop-Location }
