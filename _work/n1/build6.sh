cd /tmp/claude-0/s/865274369941/scratchpad/n1; PY=../v4/bl/bin/python
(for i in 1 2; do $PY b/pose.py $i > b5_pose$i.log 2>&1; done) & $PY b/fight.py > b5_fight.log 2>&1; wait
grep -hE "SAVED|Error|line |gap|embers|no node" b5_*.log; rm -rf pv/n6b; bash b/pvs.sh bl/fight.blend pv/n6b 168 330 3
