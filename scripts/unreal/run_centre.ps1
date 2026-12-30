# Run from a prepared SurveyAreas03 checkout. Each pass uses a fresh UE process.
param(
    [Parameter(Mandatory)][ValidatePattern('^SurveyCentre[A-Za-z0-9]+$')][string]$Level,
    [string]$Editor='D:/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe',
    [switch]$AnglesOnly, [switch]$Recapture, [switch]$BeforeOnly, [switch]$ReuseBefore
)
$ErrorActionPreference='Stop'
$base='SurveyAreas03'
function Invoke-CentrePass($Map,$Script,$Mode,$Success) {
    $python=(Resolve-Path "$PSScriptRoot/$Script.py").Path
    $log="Study-$Map-$Mode.log"
    $options='"'+$project+'" -ExecutePythonScript="'+$python+'" -CFStudy=centre -CFLevel='+$Map+' -Unattended -NoSplash -NoSound -NoSourceControl -RenderOffscreen -NoThrottle -ResX=1600 -ResY=1000 -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False -log='+$log
    if ($AnglesOnly){$options+=' -CFAngles'}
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
    if ($AnglesOnly){
        & $py scripts/audit/centre_angles.py prepare
        if ($LASTEXITCODE){throw 'Angles preparation failed'}
        foreach($revision in @('SurveyCentre06',$Level)){
            Invoke-CentrePass $revision compare_building angles 'Building capture complete'
        }
        & $py scripts/audit/centre_angles.py $Level
        if ($LASTEXITCODE){throw 'Angles review failed'}
        return
    }
    $exists=Test-Path "unreal/CityForge/Content/CityForge/$Level"
    if ($exists -ne $Recapture.IsPresent){throw 'Use a fresh name to build or -Recapture for an existing map'}
    & $py scripts/unreal/centre_views.py
    if ($LASTEXITCODE){throw 'Camera selection failed'}
    if (!$ReuseBefore){Invoke-CentrePass $base compare_building before 'Building capture complete'}
    if ($BeforeOnly){return}
    if (!$Recapture){
        & $py scripts/unreal/centre_ground.py
        if ($LASTEXITCODE){throw "Clearance check failed"}
        & runs/street-venv/Scripts/python.exe scripts/unreal/centre_export.py
        if ($LASTEXITCODE){throw 'Centre export failed'}
        Invoke-CentrePass $Level centre_level build "Centre saved $Level"
    }
    Invoke-CentrePass $Level compare_building after 'Building capture complete'
    & $py scripts/audit/centre_roofs.py
    if ($LASTEXITCODE){throw "Centre roof measurements failed"}
    & $py scripts/audit/centre_review.py $Level
    if ($LASTEXITCODE){throw 'Centre review failed'}
} finally { Pop-Location }
