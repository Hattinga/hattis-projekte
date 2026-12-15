# Optional NVIDIA frame generation for Windows x64: builds the adapter for
# NVIDIA Optical Flow FRUC (Optical Flow SDK 5.x) and installs it next to the
# viewer, together with NVIDIA's NvOFFRUC.dll and cudart64_110.dll from the SDK.
#
# From PowerShell in FrameRush after building the release executable:
#   .\scripts\build-fruc.ps1 -SdkRoot C:\OpticalFlowSDK -Check
# For the copy installed by install.ps1 (Start menu), add -Installed. Later
# launches can skip the compiler with -SkipBuild:
#   .\scripts\build-fruc.ps1 -SdkRoot C:\OpticalFlowSDK -SkipBuild -Launch -ViewerArgs @('--frame-gen','nvidia','--overlay')
#
# The NVIDIA files are copied next to the EXE on this PC only. Never commit or
# package them; install.ps1 -Uninstall removes them with the installed copy.
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $SdkRoot,
    [string] $ExePath,
    [switch] $Installed,
    [switch] $Launch,
    [switch] $Check,
    [switch] $SkipBuild,
    [string[]] $ViewerArgs = @()
)
$ErrorActionPreference = 'Stop'
if ($Check -and $Launch) { throw 'Use -Check or -Launch separately.' }
if ($Installed -and $ExePath) { throw 'Use -Installed or -ExePath, not both.' }
$root = Split-Path -Parent $PSScriptRoot
if ($Installed) {
    $ExePath = Join-Path $env:LOCALAPPDATA 'Programs\FrameRush\FrameRush.exe'
} elseif (-not $ExePath) {
    $ExePath = Join-Path $root 'target\release\framerush.exe'
    if (Test-Path -LiteralPath (Join-Path $root 'FrameRush.exe') -PathType Leaf) {
        $ExePath = Join-Path $root 'FrameRush.exe'
    }
}
if (-not (Test-Path -LiteralPath $ExePath -PathType Leaf)) {
    throw "Build or install FrameRush first, or specify -ExePath. Missing $ExePath"
}
$exe = (Get-Item -LiteralPath $ExePath).FullName
$target = Split-Path -Parent $exe
$dll = Join-Path $target 'FrameRushFruc.dll'

# Accept the extracted folder or the Optical_Flow_SDK_5.x.y folder inside it.
$header = Get-ChildItem -LiteralPath $SdkRoot -Recurse -Depth 3 -Filter 'NvOFFRUC.h' -File |
    Where-Object { $_.Directory.Name -eq 'Interface' } | Select-Object -First 1
if (-not $header) { throw "NvOFFRUC\Interface\NvOFFRUC.h not found under $SdkRoot. Extract the Optical Flow SDK there." }
$fruc = $header.Directory.Parent.FullName
$include = $header.Directory.FullName
$cudaInclude = Join-Path $fruc 'NvOFFRUCSample\cudart_header'
$runtime = Join-Path $fruc 'NvOFFRUCSample\bin\win64'
$nvidiaFiles = @('NvOFFRUC.dll', 'cudart64_110.dll')
foreach ($path in @((Join-Path $cudaInclude 'cuda.h')) + ($nvidiaFiles | ForEach-Object { Join-Path $runtime $_ })) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "Missing $path in the Optical Flow SDK." }
}
foreach ($name in $nvidiaFiles) {
    $signature = Get-AuthenticodeSignature -LiteralPath (Join-Path $runtime $name)
    if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Subject -notmatch '^CN=NVIDIA Corporation,') {
        throw "$name in $runtime is not signed by NVIDIA ($($signature.Status))."
    }
}

if (-not $SkipBuild) {
    $source = (Get-Item -LiteralPath (Join-Path $root 'native\fruc\adapter.cpp')).FullName
    $installer = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer"
    $vswhere = Join-Path $installer 'vswhere.exe'
    if (-not (Test-Path -LiteralPath $vswhere -PathType Leaf)) {
        throw 'Install Visual Studio 2022 or newer (or its Build Tools) with Desktop development with C++.'
    }
    $vs = & $vswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
    if (-not $vs) { throw 'Install Visual Studio 2022 or newer (or its Build Tools) with Desktop development with C++.' }
    $devShell = Join-Path $vs 'Common7\Tools\Launch-VsDevShell.ps1'

    # Isolate the MSVC environment and create build artifacts outside the SDK.
    $build = Start-Job -ArgumentList $devShell,$installer,$include,$cudaInclude,$source -ScriptBlock {
        param($shell,$installer,$include,$cudaInclude,$source)
        $ErrorActionPreference = 'Stop'
        # Launch-VsDevShell.ps1 calls vswhere.exe by name.
        $env:PATH = "$installer;$env:PATH"
        & $shell -Arch amd64 -HostArch amd64 -SkipAutomaticLocation | Out-Null
        $out = Join-Path ([IO.Path]::GetTempPath()) "FrameRushFruc-$([guid]::NewGuid())"
        New-Item -ItemType Directory -Path $out | Out-Null
        Push-Location -LiteralPath $out
        $options = @('/nologo','/std:c++17','/EHsc','/LD','/O2','/MD','/W4',"/I$include","/I$cudaInclude",$source)
        $compiler = (Get-Command cl.exe -CommandType Application).Source
        # MSVC sends some non-fatal diagnostics to stderr. Its exit code is authoritative.
        $ErrorActionPreference = 'Continue'
        & $compiler @options /link /MACHINE:X64 /OUT:FrameRushFruc.dll 2>&1 | ForEach-Object { "$_" }
        $ErrorActionPreference = 'Stop'
        if ($LASTEXITCODE -ne 0) { throw "FRUC adapter build failed in $out" }
        Pop-Location
        # The caller installs the DLL from here, then removes the folder.
        Join-Path $out 'FrameRushFruc.dll'
    }
    $output = @(Receive-Job -Job $build -Wait -AutoRemoveJob)
    $built = $output[-1]
    $output | Select-Object -SkipLast 1 | ForEach-Object { Write-Host $_ }
    if (-not (Test-Path -LiteralPath $built -PathType Leaf)) { throw 'FRUC adapter build produced no DLL.' }
    # A running viewer keeps its DLLs locked.
    $running = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $exe }
    if ($running) { throw "Close FrameRush ($exe) first." }
    Copy-Item -LiteralPath $built -Destination $dll -Force
    $folder = Split-Path -Parent $built
    Get-ChildItem -LiteralPath $folder -File | Remove-Item
    Remove-Item -LiteralPath $folder
}
if (-not (Test-Path -LiteralPath $dll -PathType Leaf)) {
    throw "Missing $dll. Build once without -SkipBuild."
}
foreach ($name in $nvidiaFiles) {
    $source = Join-Path $runtime $name
    $copy = Join-Path $target $name
    $current = Test-Path -LiteralPath $copy -PathType Leaf
    if (-not $current -or (Get-FileHash -LiteralPath $copy).Hash -ne (Get-FileHash -LiteralPath $source).Hash) {
        Copy-Item -LiteralPath $source -Destination $copy -Force
    }
}
Write-Host "FRUC adapter and NVIDIA runtime installed next to $exe"
if ($Check) {
    & (Join-Path $PSScriptRoot 'check-effects.ps1') -ExePath $exe -Nvidia
} elseif ($Launch) {
    & $exe @ViewerArgs | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "FrameRush exited with code $LASTEXITCODE" }
}
