#!/bin/bash
# all lines of one episode: speak, listen back, retry the bad ones
cd "$(dirname "$0")"; export HF_HOME=$HOME/.turkce-ses/hf HF_HUB_OFFLINE=1
python3 refs.py
for i in 1 2 3 4 5; do
  ${CORES:+taskset -c $CORES} "$HOME/.turkce-ses/env/bin/python" tts.py "$1" 2>/dev/null
  r=$("$HOME/.turkce-ses/kontrol/bin/python" check.py "$1"); echo "$r"
  [[ "$r" == *"FAILS 0"* ]] && break
done
