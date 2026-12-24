# pvs.sh blend out f0 f1 step  -> parallel low-res preview + sheet
cd /tmp/claude-0/s/865274369941/scratchpad/n1; PY=../v4/bl/bin/python; B=$1;O=$2;A=$3;Z=$4;S=$5
for i in 0 1 2 3; do $PY b/rend.py $B $O $((A+i*S)) $Z $((S*4)) 480 270 4 0 1 > $O.$i.log 2>&1 & done; wait
grep -hE "rror" $O.*.log | sort | uniq -c | head
ls $O/*.jpg | sort > $O.txt; ../v4/bl/bin/python - "$O" "$S" <<'P'
import sys,cv2,glob,numpy as np
o=sys.argv[1]; F=sorted(glob.glob(o+'/*.jpg')); K=6
I=[]
for f in F:
    a=cv2.resize(cv2.imread(f),(400,225)); n=int(f[-9:-4]); cv2.putText(a,f'{n/60:.2f}',(4,18),0,.55,(0,255,255),1,16); I.append(a)
while len(I)%K: I.append(np.zeros_like(I[0]))
R=[np.hstack(I[i:i+K]) for i in range(0,len(I),K)]; n=10
for k in range(0,len(R),n): cv2.imwrite(f'{o}_s{k//n}.jpg',np.vstack(R[k:k+n]),[1,88])
print(len(F),'frames')
P
