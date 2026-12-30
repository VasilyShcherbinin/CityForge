# Copy reviewed levels and their generated assets, preserving package paths.
param([Parameter(Mandatory)][string]$Project, [switch]$StreetOnly, [switch]$CityDetailOnly)
$ErrorActionPreference = "Stop"
$target = Get-Item -LiteralPath $Project
if ($target.Extension -ne ".uproject") { throw "Expected a .uproject file" }
$source = (Resolve-Path "$PSScriptRoot\..\..\unreal\CityForge\Content\CityForge").Path
$dest = Join-Path $target.DirectoryName "Content\CityForge"
$folders = "Marina","Southampton","ClearDay"
if ($CityDetailOnly) {
    if ($StreetOnly) { throw "Install each layer separately" }
    $folders = @("CityDetail")
    foreach ($base in "Southampton","ClearDay","StreetLife") {
        if (!(Test-Path "$dest\$base\L_$base.umap")) { throw "Install $base first" }
    }
    if (!(Test-Path "$dest\StreetAssets\Meshes")) { throw "Missing StreetAssets" }
} elseif ($StreetOnly) {
    $folders = "StreetAssets","StreetLife"
    foreach ($base in "Southampton","ClearDay") {
        if (!(Test-Path "$dest\$base\L_$base.umap")) { throw "Install $base first" }
    }
} elseif (Test-Path -LiteralPath $dest) { throw "Existing CityForge folder in target project" }
$files = foreach ($level in $folders) {
    if (Test-Path -LiteralPath "$dest\$level") { throw "Existing destination $level" }
    if ($level -ne "StreetAssets" -and !(Test-Path "$source\$level\L_$level.umap")) { throw "Missing map $level" }
    Get-ChildItem "$source\$level" -Recurse -File | Where-Object { $_.Extension -in ".uasset",".umap" }
}
foreach ($file in $files) {
    $path = Join-Path $dest $file.FullName.Substring($source.Length + 1)
    [void][System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($path))
    [System.IO.File]::Copy($file.FullName, $path, $false)
    if ((Get-FileHash -LiteralPath $path).Hash -ne (Get-FileHash -LiteralPath $file.FullName).Hash) {
        throw "Verification failed for $path"
    }
}
Write-Output "Verified $($files.Count) generated packages in $dest"
