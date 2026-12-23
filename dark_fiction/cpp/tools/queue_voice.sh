#!/bin/bash
# After engine/voice2.py: finished episodes (05-12) get the new voices patched in, the rest (13-20) are rendered in full.
# Each one waits for its "VOICED epNN" line in the voice log. Leaves build/VOICE_DONE or build/VOICE_FAILED. build_stop ends it.
cd "$(dirname "$0")/.."; LOG=${LOG:-/home/user/tts/voice.log}
while pgrep -f "engine/voice2.py" >/dev/null; do [ -f build_stop ] && exit; sleep 3; done   # voices first: sharing the CPU makes both crawl
for d in "$@"; do
  rm -f $d/build/VOICE_DONE $d/build/VOICE_FAILED
  until grep -q "VOICED $d" $LOG; do [ -f build_stop ] && exit; sleep 3; done
  [ -f build_stop ] && exit
  if [ -f $d/build/DONE ]; then tools/revoice.sh $d; else tools/make.sh $d; fi > $d/build/revoice.log 2>&1 && touch $d/build/DONE $d/build/VOICE_DONE || touch $d/build/VOICE_FAILED
  tools/dense.sh $d >/dev/null 2>&1
done
