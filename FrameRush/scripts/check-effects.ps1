# Synthetic viewer checks only. Run from the checkout or unpacked preview.
# For NVIDIA, use build-vfx.ps1 -SdkRoot <path> -Check to set the SDK paths.
[CmdletBinding()]
param(
    [string] $ExePath,
    [switch] $Nvidia,
    [ValidateRange(4, 60)] [int] $Seconds = 6
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if (-not $ExePath) {
    $ExePath = Join-Path $root 'FrameRush.exe'
    if (-not (Test-Path -LiteralPath $ExePath -PathType Leaf)) {
        $ExePath = Join-Path $root 'target\release\framerush.exe'
    }
}
$exe = (Get-Item -LiteralPath $ExePath).FullName
$suite = Join-Path ([IO.Path]::GetTempPath()) "FrameRush-check-$([guid]::NewGuid())"
$mode = if ($Nvidia) { 'nvidia' } else { 'motion' }
$cases = @(
    @{ Name='paired-off'; Options=@('--synthetic-pairs'); Expected='30 IN 60' }
    @{ Name='paired-on'; Options=@('--synthetic-pairs','--frame-gen',$mode); Generate=$true; Expected='30 IN 60' }
    @{ Name='distinct'; Options=@('--synthetic','--fps','60','--frame-gen',$mode); Expected='60 IN 60' }
    @{ Name='native'; Options=@('--synthetic','--fps','30','--frame-gen',$mode); Generate=$true }
)
if ($Nvidia) {
    $cases += @{ Name='deblur'; Options=@('--synthetic','--rtx-deblur'); Deblur=$true }
    $cases += @{ Name='both'; Options=@('--synthetic-pairs','--frame-gen',$mode,'--rtx-deblur'); Generate=$true; Deblur=$true }
}
Write-Host "Testing $exe with $mode. Logs and isolated settings in $suite"
$roaming, $local, $rustLog = $env:APPDATA, $env:LOCALAPPDATA, $env:RUST_LOG
$failed = 0
try {
    foreach ($case in $cases) {
        $folder = New-Item -ItemType Directory -Force -Path (Join-Path $suite $case.Name)
        $env:APPDATA = $env:LOCALAPPDATA = $folder.FullName
        $env:RUST_LOG = 'warn,framerush=debug'
        $options = $case.Options + @('--no-audio','--overlay','--exit-after',"$Seconds")
        $viewer = Start-Process -FilePath $exe -ArgumentList $options -WindowStyle Hidden -PassThru
        if (-not $viewer.WaitForExit(($Seconds + 15) * 1000)) {
            $viewer.Kill()
            throw "Timed out in $($case.Name)"
        }
        $log = Join-Path $folder.FullName 'FrameRush\framerush.log'
        if ($viewer.ExitCode -ne 0 -or -not (Test-Path -LiteralPath $log)) {
            throw "Viewer failed in $($case.Name), exit code $($viewer.ExitCode)"
        }
        $line = Get-Content -LiteralPath $log -Tail 10 |
            Where-Object { $_ -match 'final statistics' } | Select-Object -Last 1
        if ($line -notmatch 'shown=(\d+) .*generated=(\d+) enhanced=(\d+) effects=(.*)') {
            throw "Missing final statistics in $log"
        }
        $shown, $generated, $enhanced, $status = [int]$Matches[1], [int]$Matches[2], [int]$Matches[3], $Matches[4]
        # Longest gap between presents in the per-second debug lines. Startup
        # stays below about 60 ms. A gap near 1000 ms means a blocked acquire.
        $gap = (Get-Content -LiteralPath $log | ForEach-Object {
            if ($_ -match 'present interval min \S+ max ([\d.]+) ms') { [double]$Matches[1] }
        } | Measure-Object -Maximum).Maximum
        if ($gap -gt 250) { Write-Warning "Presentation stalled for $gap ms in $($case.Name)." }
        $ok = ($shown -gt 0) -and (($generated -gt 0) -eq [bool]$case.Generate) -and
              (($enhanced -gt 0) -eq [bool]$case.Deblur) -and ($status -notmatch 'UNAVAILABLE') -and
              ($gap -le 250)
        if ($case.Expected -and -not ($status.Contains($case.Expected))) {
            Write-Warning "Unstable cadence at shutdown in $($case.Name), check the log for drops."
        }
        if (-not $ok) { $failed++ }
        [PSCustomObject]@{ Case=$case.Name; Pass=$ok; Shown=$shown; Generated=$generated; Enhanced=$enhanced; MaxGapMs=$gap; Status=$status }
    }
} finally {
    $env:APPDATA, $env:LOCALAPPDATA, $env:RUST_LOG = $roaming, $local, $rustLog
}
if ($failed) { throw "$failed effect check(s) failed. See $suite" }
