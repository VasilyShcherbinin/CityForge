# Add a standalone driving level to an existing CityDetail project.
param(
    [Parameter(Mandatory)][string]$Project,
    [string]$Editor = 'D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe',
    [switch]$DesktopShortcut
)
$ErrorActionPreference = 'Stop'
$target = Get-Item -LiteralPath $Project
$engine = Get-Item -LiteralPath $Editor
$base = $target.DirectoryName
$src = (Resolve-Path "$PSScriptRoot\..\..\unreal\CityForge").Path
$drive = 'Content\CityForge\Drive'
$plugin = 'Plugins\CityForgeDrive'
if ($target.Extension -ne '.uproject') { throw 'Specify the target .uproject' }
if (!(Test-Path -LiteralPath "$base\Content\CityForge\CityDetail\L_CityDetail.umap")) { throw 'Install CityDetail first' }
if ((Test-Path -LiteralPath "$base\$drive") -or (Test-Path -LiteralPath "$base\$plugin")) {
    throw 'An existing driving level or plugin is present. Nothing replaced.'
}
$metadata = 'Binaries\Win64\UnrealEditor.modules'
$build = (Get-Content "$src\$plugin\$metadata" -Raw | ConvertFrom-Json).BuildId
if ($build -ne (Get-Content "$($engine.DirectoryName)\UnrealEditor.modules" -Raw | ConvertFrom-Json).BuildId) {
    throw 'Build CityForgeDrive with the target engine first'
}
$files = @(
    Get-Item "$src\$drive\L_Drive.umap","$src\$drive\ground.bin"
    Get-ChildItem "$src\$drive\Meshes\*.uasset" -File
    Get-Item "$src\$plugin\CityForgeDrive.uplugin","$src\$plugin\$metadata","$src\$plugin\Binaries\Win64\UnrealEditor-CityForgeDrive.dll"
    Get-ChildItem "$src\$plugin\Source" -File -Recurse
)
if (@($files | Where-Object Extension -eq '.uasset').Count -ne 13) { throw 'Missing car parts' }
foreach ($file in $files) {
    $dest = Join-Path $base $file.FullName.Substring($src.Length+1)
    [void][System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($dest))
    [System.IO.File]::Copy($file.FullName,$dest,$false)
    if ((Get-FileHash -LiteralPath $dest).Hash -ne (Get-FileHash -LiteralPath $file.FullName).Hash) {
        throw "Failed verification for $dest"
    }
}
Write-Output "Verified $($files.Count) files in $base"
if ($DesktopShortcut) {
    $file = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Drive Southampton.lnk'
    if (Test-Path -LiteralPath $file) { throw "Existing shortcut left intact at $file" }
    $link = (New-Object -ComObject WScript.Shell).CreateShortcut($file)
    $link.TargetPath = $engine.FullName
    $link.WorkingDirectory = $base
    $link.Arguments = '"'+$target.FullName+'" /Game/CityForge/Drive/L_Drive -game -windowed -ResX=1600 -ResY=900 -NoSplash -NoSourceControl -ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False'
    $link.Description = 'Start on Canute Road. W accelerates, A and D steer, S brakes and reverses.'
    $link.Save()
    Write-Output $file
}
