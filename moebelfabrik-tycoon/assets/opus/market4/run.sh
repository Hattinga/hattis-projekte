cd "$(dirname "$0")"; "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -t 2 --python-exit-code 1 -P ${1:-build.py} ${@:2} 2>&1 | grep -v "INFO\|^Info\|^$"
