# Optional VFX adapter for Windows x64, NVIDIA Video Effects SDK 1.3.x.
# From PowerShell in FrameRush after building the release executable:
# .\scripts\build-vfx.ps1 -SdkRoot C:\VFXSDK -Launch -ViewerArgs @('--synthetic', '--fps', '30', '--frame-gen', 'nvidia', '--overlay')
# Add -SkipBuild on later launches. No SDK files are bundled or copied.
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $SdkRoot,
    [string] $ExePath,
    [switch] $Launch,
    [switch] $Check,
    [switch] $SkipBuild,
    [string[]] $ViewerArgs = @()
)
$ErrorActionPreference = 'Stop'
if ($Check -and $Launch) { throw 'Use -Check or -Launch separately.' }
$root = Split-Path -Parent $PSScriptRoot
if (-not $ExePath) {
    $ExePath = Join-Path $root 'target\release\framerush.exe'
    if (Test-Path -LiteralPath (Join-Path $root 'FrameRush.exe') -PathType Leaf) {
        $ExePath = Join-Path $root 'FrameRush.exe'
    }
}
if (-not (Test-Path -LiteralPath $ExePath -PathType Leaf)) {
    throw "Build FrameRush first or specify -ExePath. Missing $ExePath"
}
$exe = (Get-Item -LiteralPath $ExePath).FullName
$dll = Join-Path (Split-Path -Parent $exe) 'FrameRushVfx.dll'
$sdk = (Get-Item -LiteralPath $SdkRoot).FullName
$features = @('nvVFXVideoFrameGeneration', 'nvVFXVideoSuperRes')
$bins = @(Join-Path $sdk 'bin')
foreach ($feature in $features) {
    $bins += Join-Path $sdk "features\$feature\bin"
}
foreach ($dir in $bins) {
    if (-not (Test-Path -LiteralPath $dir -PathType Container)) {
        throw "Missing $dir. Install the Windows x64 VFX SDK core and both video features."
    }
}
if (-not $SkipBuild) {
    $source = (Get-Item -LiteralPath (Join-Path $root 'native\vfx\adapter.cpp')).FullName
    $vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
    if (-not (Test-Path -LiteralPath $vswhere -PathType Leaf)) {
        throw 'Install Visual Studio 2022 or newer with Desktop development with C++.'
    }
    $vs = & $vswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
    if (-not $vs) { throw 'Install Visual Studio 2022 or newer with Desktop development with C++.' }
    $devShell = Join-Path $vs 'Common7\Tools\Launch-VsDevShell.ps1'

    # Isolate the MSVC environment and create build artifacts outside the SDK.
    $build = Start-Job -ArgumentList $devShell,$sdk,$features,$source,$dll -ScriptBlock {
        param($shell,$sdk,$features,$source,$dll)
        $ErrorActionPreference = 'Stop'
        & $shell -Arch amd64 -HostArch amd64 -SkipAutomaticLocation
        $out = Join-Path ([IO.Path]::GetTempPath()) "FrameRushVfx-$([guid]::NewGuid())"
        New-Item -ItemType Directory -Path $out | Out-Null
        Push-Location -LiteralPath $out
        $options = @('/nologo','/std:c++17','/EHsc','/LD','/O2','/MD','/W4',
                     "/I$sdk\include","/I$sdk\nvvfx\include")
        foreach ($feature in $features) {
            $options += "/I$sdk\features\$feature\include"
        }
        $options += $source
        # Match the import-library and proxy layouts supported by the SDK samples.
        foreach ($name in 'VideoFX','NVCVImage') {
            $lib = @("$sdk\lib\$name.lib","$sdk\bin\$name.lib") |
                Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
            if ($lib) {
                $options += $lib
            } else {
                $proxy = if ($name -eq 'VideoFX') { 'nvVideoEffectsProxy.cpp' } else { 'nvCVImageProxy.cpp' }
                $options += (Get-Item -LiteralPath "$sdk\nvvfx\src\$proxy").FullName
            }
        }
        $compiler = (Get-Command cl.exe -CommandType Application).Source
        # MSVC sends some non-fatal diagnostics to stderr. Its exit code is authoritative.
        $ErrorActionPreference = 'Continue'
        & $compiler @options /link /MACHINE:X64 /OUT:FrameRushVfx.dll 2>&1 | ForEach-Object { "$_" }
        $ErrorActionPreference = 'Stop'
        if ($LASTEXITCODE -ne 0) { throw "VFX adapter build failed in $out" }
        Copy-Item -LiteralPath '.\FrameRushVfx.dll' -Destination $dll -Force
        Pop-Location
        # Preserve failed builds for diagnostics. A successful build only needs the installed DLL.
        foreach ($file in Get-ChildItem -LiteralPath $out -File) {
            Remove-Item -LiteralPath $file.FullName
        }
        Remove-Item -LiteralPath $out
    }
    Receive-Job -Job $build -Wait -AutoRemoveJob
}
if (-not (Test-Path -LiteralPath $dll -PathType Leaf)) {
    throw "Missing $dll. Build once without -SkipBuild."
}
Write-Host "VFX adapter $dll"
if ($Launch -or $Check) {
    $savedPath = $env:PATH
    try {
        # The core and feature DLLs are installed in different directories.
        $env:PATH = ($bins -join ';') + ';' + $savedPath
        if ($Check) {
            & (Join-Path $PSScriptRoot 'check-effects.ps1') -ExePath $exe -Nvidia
        } else {
            & $exe @ViewerArgs | Out-Host
            if ($LASTEXITCODE -ne 0) { throw "FrameRush exited with code $LASTEXITCODE" }
        }
    } finally {
        $env:PATH = $savedPath
    }
}
