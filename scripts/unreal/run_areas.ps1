# Run from a prepared SurveyAutumn03 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyAreas[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [switch]$Recapture
)
$ErrorActionPreference='Stop'
$base='SurveyAutumn03'
function Invoke-AreasPass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Study-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=areas -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log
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
    & $py scripts/unreal/area_views.py
    if ($LASTEXITCODE){throw 'Missing Tide views'}
    if (!$Recapture){
        foreach($pass in @("layout","kerbs","plants","leaves")){
            & $py "scripts/unreal/area_$pass.py"
            if ($LASTEXITCODE){throw "District generator failed for $pass"}
        }
        & runs/street-venv/Scripts/python.exe scripts/unreal/area_export.py
        if ($LASTEXITCODE){throw 'District export failed'}
        Invoke-AreasPass $Level area_level build "Areas saved $Level"
    }
    Invoke-AreasPass $base compare_building before 'Building capture complete'
    Invoke-AreasPass $Level compare_building after 'Building capture complete'
    Invoke-AreasPass $base finish_profile repeat "Finish profile complete $base"
    Invoke-AreasPass $Level finish_profile street "Finish profile complete $Level"
    & $py scripts/audit/area_review.py $Level
    if ($LASTEXITCODE){throw 'Capture verification failed'}
    & node scripts/audit/test_finish.mjs --areas
    if ($LASTEXITCODE){throw 'Browser verification failed'}
} finally { Pop-Location }
