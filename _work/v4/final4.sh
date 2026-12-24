#!/usr/bin/env bash
# renders v4 chunks (resumable), then encodes with mix4.wav
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p ch out; N=1784; export OPENBLAS_NUM_THREADS=1 CVT=1
for a in $(seq 0 56 $((N-1))); do echo "$a $((a+56<N?a+56:N))"; done | xargs -P 4 -L1 bash -c 'f=$(printf ch/%04d.mjpg $0); [ -s $f ] || { if [ $1 -gt 1605 ]; then while [ $(ls r3d/D_????.png | wc -l) -lt 179 ]; do sleep 3; done; fi; python3 r4.py h full $0 $1 $f.tmp 2>/dev/null && mv $f.tmp $f && echo done $f; }'
