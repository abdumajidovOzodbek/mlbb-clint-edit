cd /tmp/claude-0/s/865274369941/scratchpad/n1; PY=../v4/bl/bin/python
(for i in 1 2; do $PY b/pose.py $i > b10_p$i.log 2>&1; done) & $PY b/fight.py > b10_f.log 2>&1; wait
grep -hE "SAVED|Error|line |gap" b10_*.log
rm -rf pv/f12 pv/f12b pv/p12 pv/p22; bash b/pvs.sh bl/fight.blend pv/f12 336 480 6; bash b/pvs.sh bl/fight.blend pv/f12b 0 48 4; bash b/pvs.sh bl/fight.blend pv/f12c 110 180 6; bash b/pvs.sh bl/pose1.blend pv/p12 0 299 15;  bash b/pvs.sh bl/pose2.blend pv/p22 0 250 15
$PY - <<'P'
import cv2,numpy as np
for o in('f12b','f12c'): pass
P
