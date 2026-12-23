#!/usr/bin/env bash
# renders v3 from cl/ + up/ (resumable)
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p ch out; N=2080; export OPENBLAS_NUM_THREADS=1 CVT=1
for m in v h; do for a in $(seq 0 104 $((N-1))); do echo "$m $a $((a+104<N?a+104:N))"; done; done | xargs -P 4 -L1 bash -c 'f=$(printf ch/%s%04d.mjpg $0 $1); [ -s $f ] || { python3 r3.py $0 full $1 $2 $f.tmp && mv $f.tmp $f && echo done $f; }'
enc(){ cat ch/$1????.mjpg | ffmpeg -v error -y -f mjpeg -framerate 60 -i - -i mix3.wav -map 0:v -map 1:a -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset slow -crf 17 -maxrate 20M -bufsize 40M -g 120 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af "volume=0.3dB,alimiter=limit=0.9:level=0" -c:a aac -b:a 256k -shortest -movflags +faststart "out/$2"; }
enc v Clint_V3_TikTok_9x16_1440p.mp4; enc h Clint_V3_YouTube_16x9_1440p.mp4; ls -la out
