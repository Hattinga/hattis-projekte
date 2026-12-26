#!/bin/bash
cd "$(dirname "$0")"; f=$1; shift; "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python-exit-code 1 -P $f -- "$@" 2>&1 | grep -v "INFO\|^$\|^Blender\|^[0-9:.]* *render  *| \(Fra\|Remaining\)\|Fra:"; exit ${PIPESTATUS[0]}
