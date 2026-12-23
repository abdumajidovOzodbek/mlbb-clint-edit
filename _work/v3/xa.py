import cv2,numpy as np,sys
from plan import need
n=sys.argv[1]; c=cv2.VideoCapture(f'/home/user/mlbb-clint-edit/_work/clips/{n}.mp4'); R=[]; F={}
X,Y=1485,173; yy,xx=np.mgrid[-70:70,-70:70]; r=np.hypot(xx,yy); arm=((abs(xx-yy)<4)|(abs(xx+yy)<4))&(r<18); bg=(r>30)&(r<56); nd={i for (q,b),v in need().items() if q==n for i in v}; t=0
while 1:
    ok,f=c.read()
    if not ok: break
    q=f[Y-70:Y+70,X-70:X+70].astype(float).mean(2); v=(q[arm].mean()-q[bg].mean())/(q[bg].std()+8); R.append(v)
    if v>2 and t in nd: F[t]=cv2.resize(f,(480,222),interpolation=cv2.INTER_AREA)
    t+=1
on=sorted(F); print(n,len(on),on)
if on: cv2.imwrite(f'xa_{n}.jpg',np.hstack([F[on[int(k)]] for k in np.linspace(0,len(on)-1,4)]))
np.save(f'{n}_xb.npy',np.array(R))
