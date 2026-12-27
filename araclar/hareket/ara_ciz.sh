# really drawn in-between frames for the fastest moments: ara_ciz.sh EP scene.py SHOT a-b  -> rm/SHOT/NNNN.png (ara.py keeps them: they are newer)
cd /tmp/claude-0/s/115379917798/scratchpad/ep$1; K=$3_m$4
python3 - $3 $4 $K <<'P'
import json,sys,os
s,r,k=sys.argv[1:];a,b=map(int,r.split('-'));t=json.load(open('hot/ts.json'))[s];f=f'hot/ts_{k}.json';json.dump({k:[(x+y)/2 for x,y in zip(t[a:b+1],t[a+1:b+2])]},open(f,'w'))
P
n=$(( ${4#*-} - ${4%-*} )); mkdir -p t/$K rm/$3
../bl/bin/python $2 shot=$3 key=$K ts=hot/ts_$K.json light=day f=0-$n step=1 out=t/$K res=576x1024 spp=6 th=2 mb=1 force=1 > log/$K.txt 2>&1
for i in $(seq 0 $n); do cp t/$K/$(printf %04d $i).png rm/$3/$(printf %04d $(( ${4%-*} + i ))).png && echo -n .; done; echo "GERCEK ARA $3 $4"
