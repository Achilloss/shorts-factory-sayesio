#!/bin/bash
# render_ep.sh ep : every scene of an episode, one after the other. Safe to start again: finished shots are kept.
cd "$(dirname "$0")/../.."; export EGL_PLATFORM=surfaceless
for try in 1 2; do
python3 -c "
import sys; sys.path.insert(0,'stories/unplugged'); import importlib
print('\n'.join(s['id'] for s in importlib.import_module('$1').EP['scenes']))" | while read -r sc; do
  python3 stories/blender/render_scene.py "$1" "$sc" 2>&1 < /dev/null | grep --line-buffered -E "DONE|Error|error|line [0-9]"
done
done
echo RENDER_FINISHED
