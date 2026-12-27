# fizik.sh EP scene.py SHOT... : physics check of many shots, three at a time
cd /tmp/claude-0/s/115379917798/scratchpad/ep$1; S=$2; shift 2; mkdir -p log/fz; printf '%s\n' "$@" | xargs -P 3 -I{} sh -c "../bl/bin/python ../hareket/fizik.py $S {} > log/fz/{}.txt 2>&1"; for a in "$@"; do grep -hE "^(FIZIK|BITTI)" log/fz/$a.txt || { echo "HATA $a"; grep -E "Error" log/fz/$a.txt | tail -1; }; done
