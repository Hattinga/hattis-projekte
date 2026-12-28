# Rendert die Produkt-Icons, 512 x 512. Aufruf: bash assets/marketing/produkte/render.sh
cd "$(dirname "$0")"; here=$(pwd -W); tmp=$(cygpath -m "$(mktemp -d)")
for n in double order small medium large; do "/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless --disable-gpu --allow-file-access-from-files --hide-scrollbars --user-data-dir="$tmp/$n" --virtual-time-budget=6000 --window-size=512,512 --screenshot="$here/$n.png" "file:///$here/icons.html#$n" >/dev/null 2>&1 & done; wait
