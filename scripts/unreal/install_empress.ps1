# Install a verified standalone driving study without modifying existing maps.
param(
    [Parameter(Mandatory)][string]$Project,
    [ValidatePattern('^Empress[A-Za-z0-9]*$')][string]$Level='Empress03',
    [switch]$UpdateShortcut
)
$ErrorActionPreference='Stop'
$base=(Get-Item -LiteralPath $Project).DirectoryName
$repo=(Resolve-Path "$PSScriptRoot/../..").Path
$src="$repo/unreal/CityForge"
$folder="Content/CityForge/$Level"
$preview=Get-Content "$repo/runs/empress/comparison.json" -Raw -Encoding UTF8 | ConvertFrom-Json
if($preview.level -ne $Level -or $preview.views.Count -ne 5){throw 'Capture both maps first'}
foreach($rel in 'Content/CityForge/Drive/L_Drive.umap','Content/CityForge/Drive/ground.bin','Plugins/CityForgeDrive/Binaries/Win64/UnrealEditor-CityForgeDrive.dll'){
    if ((Get-FileHash "$src/$rel").Hash -ne (Get-FileHash "$base/$rel").Hash){throw "Mismatched Drive prerequisite $rel"}
}
$files=@(Get-Item "$src/$folder/L_$Level.umap"; Get-ChildItem "$src/$folder/Meshes/*.uasset" -File)
if($files.Count -ne 13){throw 'Expected one level and twelve meshes'}
if (Test-Path "$base/$folder"){
    foreach($file in $files){
        $dest=Join-Path $base $file.FullName.Substring($src.Length+1)
        if (!(Test-Path $dest) -or (Get-FileHash $dest).Hash -ne (Get-FileHash $file.FullName).Hash){throw "Existing content left intact at $base/$folder"}
    }
} else {
    foreach($file in $files) {
        $dest=Join-Path $base $file.FullName.Substring($src.Length+1)
        [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dest))
        [IO.File]::Copy($file.FullName,$dest,$false)
        if ((Get-FileHash $dest).Hash -ne (Get-FileHash $file.FullName).Hash){ throw "File mismatch $dest" }
    }
}
Write-Output "Verified $($files.Count) installed files"
if ($UpdateShortcut) {
    $path=Join-Path ([Environment]::GetFolderPath('Desktop')) 'Drive Southampton.lnk'
    $shell=New-Object -ComObject WScript.Shell
    $link=$shell.CreateShortcut($path)
    $from='/Game/CityForge/Drive/L_Drive'
    if (!$link.Arguments.StartsWith('"'+(Resolve-Path $Project).Path+'" '+$from+' -game ')){throw 'Unexpected shortcut left intact'}
    $backup="$repo/runs/empress/Original Drive Southampton.lnk"
    [IO.File]::Copy($path,$backup,$false)
    $link.Arguments=$link.Arguments.Replace($from,"/Game/CityForge/$Level/L_$Level")
    $link.Save()
    Write-Output $shell.CreateShortcut($path).Arguments
}
