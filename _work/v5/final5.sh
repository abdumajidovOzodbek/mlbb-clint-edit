mkdir -p ch; python3 mix5.py; N=$(python3 -c "from plan5 import NFR;print(NFR)"); C=48; rm -f ch/*.tmp.mp4
seq 0 $C $((N-1)) | xargs -P4 -I{} sh -c 'o=ch/$(printf %04d {}).mp4; [ -f $o ] || python3 r5.py full {} $(({}+'$C')) $o'
ls ch/[0-9]*.mp4 | sed "s/ch\///;s/^/file '/;s/$/'/" > ch/l.txt
ffmpeg -v error -y -f concat -safe 0 -i ch/l.txt -i mix5.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17.5 -maxrate 30M -bufsize 45M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 320k -movflags +faststart f.tmp.mp4 && mv f.tmp.mp4 Clint_V5_16x9_1440p.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -of csv=p=0 Clint_V5_16x9_1440p.mp4; ls -la Clint_V5_16x9_1440p.mp4; echo finaldone
