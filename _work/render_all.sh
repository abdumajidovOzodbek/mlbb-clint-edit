#!/usr/bin/env bash
# Renders both v2 videos on Linux. Resumable: finished chunks in _work/ch are kept. Usage: bash _work/render_all.sh [workers]
set -euo pipefail; cd "$(dirname "$0")"
command -v ffmpeg >/dev/null || { (apt-get update && apt-get install -y ffmpeg) || { pip install -q imageio-ffmpeg; mkdir -p bin; ln -sf "$(python3 -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')" bin/ffmpeg; export PATH="$PWD/bin:$PATH"; }; }
python3 -c 'import cv2,scipy' 2>/dev/null || pip install -q opencv-python-headless scipy numpy
mkdir -p ch ../final; N=2180; W=${1:-$(nproc)}; export OPENBLAS_NUM_THREADS=1 CVT=1
for m in v h; do for a in $(seq 0 120 $((N-1))); do echo "$m $a $((a+120<N?a+120:N))"; done; done | xargs -P "$W" -L1 bash -c 'f=$(printf ch/%s%04d.mjpg $0 $1); [ -s $f ] || { python3 render_cloud.py $0 full $1 $2 $f.tmp && mv $f.tmp $f && echo done $f; }'
enc(){ cat ch/$1????.mjpg | ffmpeg -v error -y -f mjpeg -framerate 60 -i - -i mix2.wav -map 0:v -map 1:a -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset slow -crf 17 -maxrate 19M -bufsize 38M -g 120 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af "volume=-1.2dB,alimiter=limit=0.9:level=0" -c:a aac -b:a 256k -movflags +faststart "../final/$2"; }
enc v Clint_V2_TikTok_9x16_1440p.mp4; enc h Clint_V2_YouTube_16x9_1440p.mp4; ls -la ../final      # both must stay under GitHub's 100 MB file limit
