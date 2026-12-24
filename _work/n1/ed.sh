# ed.sh out W H threedir  -> 4 parallel parts joined with sound
cd /tmp/claude-0/s/865274369941/scratchpad/n1; PY=../v4/bl/bin/python; N=1612; o=$1; mkdir -p parts; rm -f parts/$o.*
for i in $(seq 0 15); do echo $i; done | xargs -P 4 -I{} sh -c "$PY b/edit.py parts/$o.\$(printf %02d {}).mp4 $2 $3 \$(({}*$N/16)) \$((({}+1)*$N/16)) $4 || { echo FAIL {}; touch parts/$o.FAIL; }"
[ -e parts/$o.FAIL ] && { echo "PART FAILED - not joined"; exit 1; }
for i in $(seq -w 0 15); do echo "file '$o.$i.mp4'"; done > parts/$o.txt
ffmpeg -v error -y -f concat -safe 0 -i parts/$o.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart $o.mp4; ffprobe -v error -count_packets -show_entries stream=codec_type,width,height,nb_read_packets,duration -of csv=p=0 $o.mp4; ls -la $o.mp4
