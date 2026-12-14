# Draws the FrameRush icon and writes
#   assets\framerush.ico   16-64 px as 32-bit bitmaps, 256 px as PNG
#   assets\framerush.png   256 x 256 preview
#
# Draw each size from the same two strokes. Snap horizontal edges on the
# smallest grid so the gap stays open at 16 px.
#
# Usage (from the FrameRush folder):
#   powershell -ExecutionPolicy Bypass -File scripts\make-icon.ps1
#
# The .ico is checked in; run this only after changing the design.
# scripts\package.ps1 embeds the .ico into FrameRush.exe.
param(
    [string]$OutDir = (Join-Path (Split-Path -Parent $PSScriptRoot) 'assets'),
    [int[]]$Sizes = @(16, 20, 24, 32, 40, 48, 64, 256)
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

function New-Argb([int]$a, [string]$hex) {
    $rgb = [Convert]::ToInt32($hex.TrimStart('#'), 16)
    [System.Drawing.Color]::FromArgb($a, ($rgb -shr 16) -band 255, ($rgb -shr 8) -band 255, $rgb -band 255)
}

function New-RoundedRect([float]$x, [float]$y, [float]$w, [float]$h, [float]$r) {
    $d = 2 * $r
    $p = New-Object System.Drawing.Drawing2D.GraphicsPath
    $p.AddArc($x, $y, $d, $d, 180, 90)
    $p.AddArc($x + $w - $d, $y, $d, $d, 270, 90)
    $p.AddArc($x + $w - $d, $y + $h - $d, $d, $d, 0, 90)
    $p.AddArc($x, $y + $h - $d, $d, $d, 90, 90)
    $p.CloseFigure()
    $p
}

function New-Points([float[]]$xy) {
    $points = New-Object 'System.Drawing.PointF[]' ($xy.Length / 2)
    for ($i = 0; $i -lt $points.Length; $i++) {
        $points[$i] = New-Object System.Drawing.PointF($xy[2 * $i], $xy[2 * $i + 1])
    }
    , $points
}

# Draws the icon at $size x $size pixels. All coordinates below are in a
# 256 x 256 design space; the graphics transform scales them.
function New-IconBitmap([int]$size) {
    $s = $size / 256.0
    $px = 1.0 / $s   # one device pixel in design units
    $bmp = New-Object System.Drawing.Bitmap($size, $size, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    $g.CompositingQuality = [System.Drawing.Drawing2D.CompositingQuality]::HighQuality
    $g.Clear([System.Drawing.Color]::Transparent)
    $g.ScaleTransform($s, $s)

    # A forward-leaning F cut from two offset frames. The same mark is
    # embedded in the viewer from the exported PNG.
    $tile = New-RoundedRect 6 6 244 244 55
    $ground = New-Object System.Drawing.SolidBrush((New-Argb 255 '#C6F24E'))
    $ink = New-Object System.Drawing.SolidBrush((New-Argb 255 '#10120E'))
    $g.FillPath($ground, $tile)
    foreach ($stroke in @(
        @(84, 54, 224, 54, 186, 96, 70, 96),
        @(64, 114, 168, 114, 132, 154, 96, 154, 79, 205, 34, 205)
    )) {
        $points = New-Points $stroke
        if ($size -le 32) {
            for ($i = 0; $i -lt $points.Length; $i++) {
                $points[$i].Y = [Math]::Round($points[$i].Y * $s) * $px
            }
        }
        $g.FillPolygon($ink, $points)
    }
    $ink.Dispose()
    $ground.Dispose()
    $tile.Dispose()
    $g.Dispose()
    $bmp
}

function ConvertTo-PngBytes([System.Drawing.Bitmap]$bmp) {
    $stream = New-Object System.IO.MemoryStream
    $bmp.Save($stream, [System.Drawing.Imaging.ImageFormat]::Png)
    , $stream.ToArray()
}

# Classic icon image: BITMAPINFOHEADER (height counts color + mask), 32-bit
# BGRA rows bottom-up, then the 1-bit AND mask (set where fully
# transparent). Readable by every icon consumer, unlike PNG entries.
function ConvertTo-DibBytes([System.Drawing.Bitmap]$bmp) {
    $n = $bmp.Width
    $rect = New-Object System.Drawing.Rectangle(0, 0, $n, $n)
    $data = $bmp.LockBits($rect, [System.Drawing.Imaging.ImageLockMode]::ReadOnly,
        [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $pixels = New-Object byte[] ($n * $n * 4)
    try {
        # Stride is $n * 4 for 32-bit pixels; rows are top-down.
        [System.Runtime.InteropServices.Marshal]::Copy($data.Scan0, $pixels, 0, $pixels.Length)
    } finally {
        $bmp.UnlockBits($data)
    }
    $maskStride = [int]([Math]::Ceiling($n / 32.0) * 4)
    $mask = New-Object byte[] ($maskStride * $n)
    $out = New-Object System.IO.MemoryStream
    $w = New-Object System.IO.BinaryWriter($out)
    $w.Write([uint32]40); $w.Write([int32]$n); $w.Write([int32](2 * $n))
    $w.Write([uint16]1); $w.Write([uint16]32); $w.Write([uint32]0)
    $w.Write([uint32]($pixels.Length + $mask.Length))
    $w.Write([int32]0); $w.Write([int32]0); $w.Write([uint32]0); $w.Write([uint32]0)
    for ($row = $n - 1; $row -ge 0; $row--) {
        $w.Write($pixels, $row * $n * 4, $n * 4)
        $maskRow = ($n - 1 - $row) * $maskStride
        for ($x = 0; $x -lt $n; $x++) {
            if ($pixels[($row * $n + $x) * 4 + 3] -eq 0) {
                $mask[$maskRow + ($x -shr 3)] = $mask[$maskRow + ($x -shr 3)] -bor (0x80 -shr ($x -band 7))
            }
        }
    }
    $w.Write($mask)
    $w.Flush()
    , $out.ToArray()
}

New-Item -ItemType Directory -Force $OutDir | Out-Null
$images = foreach ($size in $Sizes) {
    $bmp = New-IconBitmap $size
    if ($size -eq 256) {
        $bmp.Save((Join-Path $OutDir 'framerush.png'), [System.Drawing.Imaging.ImageFormat]::Png)
        $bytes = ConvertTo-PngBytes $bmp   # 256 px: PNG, as Windows expects
    } else {
        $bytes = ConvertTo-DibBytes $bmp
    }
    [pscustomobject]@{ Size = $size; Data = $bytes }
    $bmp.Dispose()
}

# ICO container: ICONDIR, one ICONDIRENTRY per image, then the PNG data.
$out = New-Object System.IO.MemoryStream
$w = New-Object System.IO.BinaryWriter($out)
$w.Write([uint16]0)              # reserved
$w.Write([uint16]1)              # type: icon
$w.Write([uint16]$images.Count)
$offset = 6 + 16 * $images.Count
foreach ($img in $images) {
    $dim = if ($img.Size -ge 256) { 0 } else { $img.Size }   # 0 means 256
    $w.Write([byte]$dim)         # width
    $w.Write([byte]$dim)         # height
    $w.Write([byte]0)            # palette colors
    $w.Write([byte]0)            # reserved
    $w.Write([uint16]1)          # color planes
    $w.Write([uint16]32)         # bits per pixel
    $w.Write([uint32]$img.Data.Length)
    $w.Write([uint32]$offset)
    $offset += $img.Data.Length
}
foreach ($img in $images) { $w.Write($img.Data) }
$w.Flush()
$ico = Join-Path $OutDir 'framerush.ico'
[System.IO.File]::WriteAllBytes($ico, $out.ToArray())
Write-Host ("{0}  {1} sizes, {2:N1} KB" -f $ico, $images.Count, ($out.Length / 1KB))
