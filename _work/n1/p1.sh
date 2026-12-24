cd /tmp/claude-0/s/865274369941/scratchpad/n1; PY=../v4/bl/bin/python; rm -f pv/k1_*
$PY b/st.py bl/pose1.blend pv/k1 960 540 4 0.6,1.6,2.2,2.5,3.6,4.8 >/dev/null 2>&1
$PY -c "
import cv2,glob,numpy as np
I=[cv2.imread(f) for f in sorted(glob.glob('pv/k1_*.jpg'))]; print(len(I)); cv2.imwrite('pv/k1.jpg',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I)//2*2,2)]))"
