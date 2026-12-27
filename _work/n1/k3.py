import sys; a,b=int(sys.argv[1]),int(sys.argv[2]); sys.argv=['x','n.jpg','640','360','0','0','qx']; sys.path.insert(0,'b'); import edit as E,cv2,numpy as np
for f in range(a,b): cv2.imwrite(f'kf3/{f:05d}.jpg',np.clip(E.frame(f),0,255).astype(np.uint8),[1,95])
