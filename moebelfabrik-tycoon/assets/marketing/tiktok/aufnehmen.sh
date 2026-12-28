#!/bin/bash
# bash aufnehmen.sh <Nr> ...  : nimmt Szenen (ab 21) und Kamerafahrten (bis 14) nach clips/ auf. Braucht SID, HWND und die Funktion cl aus .local/werkzeuge/env.sh.
. C:/Projekte/hattis-projekte/moebelfabrik-tycoon/.local/werkzeuge/env.sh
K="$(cd "$(dirname "$0")" && pwd -W)"; export CLIPS="$K/clips" REGION="$T/region.json"
echo 'return tostring(workspace:GetAttribute("WMTrailer"))' > $S/at.luau
for n in "$@"; do
 if [ $n -ge 21 ]; then sek=11; node $K/snippet.mjs $n > $S/r.luau; else case $n in 10|11) sek=30;; *) sek=13;; esac; node $K/film.mjs $n > $S/r.luau; fi
 bash $T/record.sh $n $sek > /dev/null & r=$!
 sleep .8; cl $S/r.luau | grep FEHLER
 wait $r; echo "$n $(cl $S/at.luau)"
done
