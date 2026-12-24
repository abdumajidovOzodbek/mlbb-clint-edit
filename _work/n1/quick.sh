cd /tmp/claude-0/s/865274369941/scratchpad/n1; PY=../v4/bl/bin/python; rm -rf px
for i in 0 1 2 3; do ( o=$((i*4)); $PY b/rend.py bl/fight.blend px/fight $o 654 16 640 360 4 1 1; $PY b/rend.py bl/pose1.blend px/pose1 $o 300 16 640 360 4 1 1; $PY b/rend.py bl/pose2.blend px/pose2 $o 252 16 640 360 4 1 1 ) > px_$i.log 2>&1 & done; wait
ls px/* | wc -l; STEP=4 CRF=20 bash b/ed.sh judge 960 540 px
