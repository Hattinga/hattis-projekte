#!/bin/bash
# record.sh messen                 Bildbereich in Studio messen (vorher snippet.mjs messen schicken)
# record.sh <Shot> <Sekunden> [fps] nimmt nur den gemessenen Bereich des Studio-Fensters auf, kein Desktop, kein Ton
# Umgebung: CLIPS Zielordner, HWND Fensternummer, REGION Datei, ENC Encoder
set -e
hier="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
F="${FFMPEG:-$LOCALAPPDATA/Programs/SYNTRA/ffmpeg.exe}"
CLIPS="${CLIPS:-$hier/clips}"; REGION="${REGION:-$hier/region.json}"
H="${HWND:-$(powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$hier/fenster.ps1" | tr -d '\r')}"
[ -n "$H" ] || { echo "Studio-Fenster nicht gefunden"; exit 1; }
if [ "$1" = messen ]; then node "$hier/messen.mjs" "$H" "$REGION"; exit; fi
[[ "$1" =~ ^[0-9]+$ && "$2" =~ ^[0-9.]+$ ]] || { sed -n 2,4p "$0"; exit 1; }
[ -f "$REGION" ] || { echo "Erst messen"; exit 1; }
fps="${3:-60}"; mkdir -p "$CLIPS"
crop=$(node -e 'const r=JSON.parse(require("fs").readFileSync(process.argv[1]));console.log(`crop_left=${r.links}:crop_top=${r.oben}:crop_right=${r.rechts}:crop_bottom=${r.unten}`)' "$REGION")
enc="${ENC:-h264_nvenc}"
case $enc in h264_nvenc) q="-preset p5 -rc vbr -cq 14 -b:v 0";; *) enc=libx264; q="-preset ultrafast -crf 12";; esac
out="$CLIPS/$(printf %02d "$1").mp4"
"$F" -v error -y -f lavfi -i "gfxcapture=hwnd=$H:capture_cursor=0:max_framerate=$fps:$crop,hwdownload,format=bgra,fps=$fps,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
 -t "$2" -c:v $enc $q -g 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv "$out"
echo "$out"
