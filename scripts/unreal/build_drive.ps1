param(
    [string]$Engine = 'D:\UE_5.9',
    [switch]$LocalSdk
)
$ErrorActionPreference = 'Stop'
Set-Location "$PSScriptRoot\..\.."
$project = (Resolve-Path unreal/CityForge/CityForge.uproject).Path
$priorSdk = $env:UE_SDKS_ROOT
try {
    if ($LocalSdk) {
        # Standalone VS 2022 NETFXSDK files from the Microsoft package catalog.
        # Only headers and AMD64 libraries are extracted. No MSI or system changes.
        $dir=(New-Item -Type Directory -Force runs/drive-sdk).FullName
        $hash='efa71d8fa8e5711d8fc6a7a1bfa761bb9cd97760dea0eb4b779bbadef8b49a6c'
        $path=Join-Path $dir sdk_tools462.cab
        if(!(Test-Path -LiteralPath $path)){
            curl.exe -fsSL "https://download.visualstudio.microsoft.com/download/pr/3e04be02-cc29-4ce0-aea5-2ad7c040b6f9/$hash/sdk_tools462.cab" -o $path
        }
        if((Get-FileHash -LiteralPath $path).Hash -ne $hash){throw "SDK hash mismatch"}
        $kit=Join-Path $dir 'HostWin64\Win64\Windows Kits\NETFXSDK\4.6.2'
        foreach($entry in @('headers','libs_amd64')){
            $dest=if($entry -eq 'headers'){"$kit\Include\um"}else{"$kit\Lib\um\x64"}
            New-Item -Type Directory -Force -Path $dest | Out-Null
            expand.exe $path "-F:SDK_netfx_${entry}_*" $dir | Out-Null
            Get-ChildItem $dir -Filter "SDK_netfx_${entry}_*_F" | ForEach-Object {
                $name=$_.Name -replace "^SDK_netfx_${entry}_",'' -replace '_F$',''
                $header = Join-Path $dest $name
                if (!(Test-Path -LiteralPath $header)) {
                    Copy-Item -LiteralPath $_.FullName -Destination $header
                } elseif ((Get-FileHash -LiteralPath $header).Hash -ne (Get-FileHash -LiteralPath $_.FullName).Hash) {
                    throw "Unexpected SDK file $header"
                }
            }
        }
        if(!(Test-Path -LiteralPath "$kit\Include\um\mscoree.h")){throw 'Missing SDK header'}
        $env:UE_SDKS_ROOT = $dir
    }
    & "$Engine\Engine\Build\BatchFiles\Build.bat" UnrealEditor Win64 Development "-Project=$project" -NoHotReloadFromIDE -WaitMutex
    if ($LASTEXITCODE -ne 0) { throw 'CityForgeDrive compilation failed' }
} finally {
    $env:UE_SDKS_ROOT = $priorSdk
}
