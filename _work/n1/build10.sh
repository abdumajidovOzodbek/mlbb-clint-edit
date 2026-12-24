cd /tmp/claude-0/s/865274369941/scratchpad/n1; PY=../v4/bl/bin/python
(for i in 1 2; do $PY b/pose.py $i > b10_p$i.log 2>&1; done) & $PY b/fight.py > b10_f.log 2>&1; wait
grep -hE "SAVED|Error|line |gap" b10_*.log
rm -rf pv/f10 pv/p10 pv/p20; bash b/pvs.sh bl/fight.blend pv/f10 300 652 6; bash b/pvs.sh bl/pose1.blend pv/p10 0 299 12;  bash b/pvs.sh bl/pose2.blend pv/p20 0 250 12
