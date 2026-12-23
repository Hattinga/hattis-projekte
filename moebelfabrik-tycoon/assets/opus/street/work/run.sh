B="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; R="$B -b --factory-startup -t 2 --python-exit-code 1 -P"
"$B" -b --factory-startup -t 2 --python-exit-code 1 -P build.py 2>&1 | grep "Meshes\|Error\|^!"
"$B" -b --factory-startup -t 2 --python-exit-code 1 -P verify.py 2>&1 | grep -v "Deprec\|INFO"

"$B" -b --factory-startup -t 2 --python-exit-code 1 -P views.py -- Ortskern Kreuzung Halt0 Auto1 2>&1 | grep -i "error\|Saved"
