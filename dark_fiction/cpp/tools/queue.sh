#!/bin/bash
# Renders episodes one at a time. An episode enters the queue when epNN/build/READY exists; leaves DONE or FAILED beside it.
cd "$(dirname "$0")/.."
while [ ! -f build_stop ]; do
  for d in ep[0-9][0-9]; do
    [ -f $d/build/READY ] || continue
    rm -f $d/build/READY $d/build/DONE $d/build/FAILED
    if [ $d = ep01 ]; then tools/make01.sh; else tools/make.sh $d; fi > $d/build/make.log 2>&1 && touch $d/build/DONE || touch $d/build/FAILED
    continue 2
  done
  sleep 5
done
