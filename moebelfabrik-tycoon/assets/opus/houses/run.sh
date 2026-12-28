"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 2 --python-exit-code 1 "$@" 2>&1 | grep -v "INFO\|^Fra\|^Saved\|^ *$\|^Time\|quit$" | tail -${TAIL:-60}
