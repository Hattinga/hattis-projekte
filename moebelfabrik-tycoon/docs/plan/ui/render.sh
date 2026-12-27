# Rendert konzepte.html mit Edge zu PNG. Aufruf: bash docs/plan/ui/render.sh
cd "$(dirname "$0")"; here=$(pwd -W); edge="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"; tmp=$(cygpath -m "$(mktemp -d)")
shot(){ "$edge" --headless --disable-gpu --allow-file-access-from-files --hide-scrollbars --user-data-dir="$tmp/$2" --virtual-time-budget=8000 --window-size=$3 --screenshot="$here/$2.png" "file:///$here/konzepte.html#$1" >/dev/null 2>&1; }
shot A 1-farbwelten 1660,850 & shot B 2-werkstatt 1660,850 & shot C 3-katalog 1660,850 & shot D 4-cartoon 1660,850 & shot E 5-leitstand 1660,850 & wait
shot alle uebersicht 1660,1490
"$edge" --headless --disable-gpu --allow-file-access-from-files --hide-scrollbars --user-data-dir="$tmp/laden" --virtual-time-budget=8000 --window-size=1660,2260 --screenshot="$here/ladebildschirme.png" "file:///$here/laden.html" >/dev/null 2>&1
