# kareler_yavas.sh EP frac...: stills of every shot, lowest priority, only while enough memory is free
cd /tmp/claude-0/s/115379917798/scratchpad/ep$1; shift
for q in "$@"; do python3 -c "
import json
for k,v in json.load(open('hot/ts.json')).items(): print(k,int(len(v)*$q))" | while read s f; do
 [ -s st/$s/$(printf %04d $f).png ] && continue
 for w in $(seq 60); do [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge 6 ] && break; sleep 20; done
 nice -n 15 bash kare.sh $s $f </dev/null; echo "$s $f $(date +%T)"; done; done; echo KARELER BITTI
