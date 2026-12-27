#!/bin/bash
# bash stimme.sh : Saetze erzeugen und Stille am Rand abschneiden
cd "$(dirname "$0")"; mkdir -p ton; FF="${FFMPEG:-$LOCALAPPDATA/Programs/SYNTRA/ffmpeg.exe}"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File stimme.ps1
for f in ton/*.wav; do "$FF" -v error -y -i $f -af "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse" ton/_t.wav && mv ton/_t.wav $f; echo "$f $("$FF" -i $f 2>&1 | grep -oE 'Duration: [0-9:.]+')"; done
