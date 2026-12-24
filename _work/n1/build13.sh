cd /tmp/claude-0/s/865274369941/scratchpad/n1; PY=../v4/bl/bin/python
(for i in 1 2; do $PY b/pose.py $i > b10_p$i.log 2>&1; done) & $PY b/fight.py > b10_f.log 2>&1; wait
grep -hE "SAVED|Error|line |gap" b10_*.log | grep -v CUEW
rm -rf pv/g1 pv/g2 pv/g3; bash b/pvs.sh bl/fight.blend pv/g1 444 652 7; bash b/pvs.sh bl/pose1.blend pv/g2 4 284 20;  bash b/pvs.sh bl/pose2.blend pv/g3 0 250 14
$PY - <<'P'
import cv2,numpy as np
cv2.imwrite('pv/g.jpg',np.vstack([cv2.imread(f'pv/g{i}_s0.jpg') for i in(1,2,3)]))
P
