rm -f pc/*.mp4; N=$(python3 -c "from plan5 import NFR;print((NFR+3)//4)"); for c in 0 1 2 3; do PV=1 python3 r5.py full $((c*N)) $((c*N+N)) pc/$c.mp4 & done; wait
ffmpeg -v error -y -f concat -i pc/l.txt -i mix5.wav -c:v copy -c:a aac -b:a 192k pv5.mp4; ffmpeg -v error -y -i pv5.mp4 -vf "select='not(mod(n,9))',scale=320:-1,tile=12x16" -frames:v 1 sheet.jpg; echo pvdone
