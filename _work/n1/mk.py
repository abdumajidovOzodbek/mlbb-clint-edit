import cv2,glob,numpy as np,sys
F=sorted(glob.glob('/tmp/claude-0/s/865274369941/scratchpad/n1/pv/'+sys.argv[1]+'_*.jpg')); I=[cv2.imread(f) for f in F]; print(len(I))
while len(I)%3: I.append(np.zeros_like(I[0]))
cv2.imwrite('/tmp/claude-0/s/865274369941/scratchpad/n1/pv/K.jpg',np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]))
