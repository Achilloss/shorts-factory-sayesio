# kareler.sh EP frac...: full-quality stills of every shot at the given fractions of its length
cd /tmp/claude-0/s/115379917798/scratchpad/ep$1; shift
for q in "$@"; do python3 -c "
import json
for k,v in json.load(open('hot/ts.json')).items(): print(k,int(len(v)*$q))" | while read s f; do bash kare.sh $s $f </dev/null; done; done; echo KARELER BITTI
