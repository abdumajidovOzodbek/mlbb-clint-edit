set -e; cd "$(dirname "$0")"
(for n in triple2 mega first unstop k10; do python3 fix2.py $n $([ $n = triple2 ] && echo all); python3 smooth.py $n fix; done) > f1.log 2>&1 & A=$!
(for n in legend2 triple1 monster legend godlike; do python3 fix2.py $n $([ $n = triple2 ] && echo all); python3 smooth.py $n fix; done) > f2.log 2>&1 & B=$!
wait $A; wait $B; python3 redo.py; python3 up2.py 4 > up2c.log 2>&1; tail -1 up2c.log; bash final.sh > final.log 2>&1; echo "render exit $?"; tail -2 final.log
