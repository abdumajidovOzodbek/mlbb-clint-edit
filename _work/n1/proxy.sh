cd /tmp/claude-0/s/865274369941/scratchpad/n1; PY=../v4/bl/bin/python
for i in 0 1 2 3; do ( $PY b/rend.py bl/fight.blend px/fight $((i*2)) 654 8 640 360 4 1 1; $PY b/rend.py bl/pose1.blend px/pose1 $((i*2)) 300 8 640 360 4 1 1; $PY b/rend.py bl/pose2.blend px/pose2 $((i*2)) 188 8 640 360 4 1 1 ) > px_$i.log 2>&1 & done; wait; echo PROXYDONE; ls px/* | wc -l
