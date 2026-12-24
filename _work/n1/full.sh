# full.sh parity(0/1): 1600x900 final 3D frames, 2 processes x 2 threads, resumable
cd /tmp/claude-0/s/865274369941/scratchpad/n1; PY=../v4/bl/bin/python; q=$1
for i in 0 1; do ( o=$((q+i*2)); $PY b/rend.py bl/fight.blend fx/fight $o 652 4 1600 900 4 1 2; $PY b/rend.py bl/pose1.blend fx/pose1 $o 134 4 1600 900 4 1 2; a=$((148+o)); $PY b/rend.py bl/pose1.blend fx/pose1 $a 299 4 1600 900 4 1 2; $PY b/rend.py bl/pose2.blend fx/pose2 $o 181 4 1600 900 4 1 2 ) > fx_$q$i.log 2>&1 & done; wait
echo DONE $q; for s in fight pose1 pose2; do echo $s $(ls fx/$s | wc -l); done; grep -c rror fx_$q*.log
