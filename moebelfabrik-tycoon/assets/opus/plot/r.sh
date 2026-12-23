cd "$(dirname "$0")"; "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b Plot.blend -t 2 --python-exit-code 1 -P render.py -- "$@" 2>&1 | grep -E "Error|error|line|Time" | cut -c1-200
