#!/bin/bash
# bash stimme.sh [Tempo] [Tempo fuer Huss] : macht aus ton/<stimme>/roh/<name>.wav (ElevenLabs, normales Tempo) ton/<stimme>/<name>.wav.
# Wie in den Trend-Videos wird die Aufnahme beschleunigt und die Tonhoehe steigt mit.
cd "$(dirname "$0")"; FF="${FFMPEG:-$LOCALAPPDATA/Programs/SYNTRA/ffmpeg.exe}"
RAND="silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
for r in ton/*/roh/[!_]*.wav; do n=$(basename $r .wav); z=$(dirname $(dirname $r))/$n.wav; T="${1:-1.35}"; [[ $n = huss* ]] && T="${2:-1.5}"
 "$FF" -v error -y -i $r -af "aresample=44100,asetrate=$(awk "BEGIN{print int(44100*$T)}"),aresample=44100,$RAND" -ac 1 $z; echo "$z $("$FF" -i $z 2>&1 | grep -oE 'Duration: [0-9:.]+')"; done
