#!/bin/bash
# render_ep.sh ep : every scene of an episode, two at a time. Safe to start again: finished shots are kept.
cd "$(dirname "$0")/../.."; export EGL_PLATFORM=surfaceless EP=$1
scenes() { python3 -c "
import sys; sys.path.insert(0,'stories/unplugged'); import importlib
print('\n'.join(s['id'] for s in importlib.import_module('$EP').EP['scenes']))"; }
one() { nice -n 5 python3 stories/blender/render_scene.py "$EP" "$1" --threads 3 $2 2>&1 < /dev/null | grep --line-buffered -E "DONE|Error|line [0-9]" | grep --line-buffered -v CUEW; }
export -f one
scenes | xargs -P 2 -I{} bash -c 'one {}'
scenes | xargs -P 2 -I{} bash -c 'one {} --wait'
echo RENDER_FINISHED
