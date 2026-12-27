import cv2,numpy as np
S=[0,40,100,150,200,240,255,263,915,925,1000,1050,1105,1170,1230,1270,1300,1360,1400,1420,1440,1480,1519,1520]
cv2.imwrite('pv/k3.jpg',np.vstack([np.hstack([cv2.putText(cv2.imread(f'kf3/{f:05d}.jpg'),f'{f/60:.2f}',(5,24),0,.7,(0,255,255),2) for f in S[i:i+4]]) for i in range(0,24,4)]))
for a,b in((0,264),(915,1520)):
    D=[]; p=None
    for f in range(a,b):
        q=cv2.imread(f'kf3/{f:05d}.jpg').astype(int)
        if p is not None: D.append((round(float(np.abs(q-p).mean()),1),f))
        p=q
    print(a,'median',sorted(D)[len(D)//2],'smallest',sorted(D)[:4],'largest',sorted(D)[-14:])
