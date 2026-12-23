import cv2,numpy as np,sys
from hud import *
cv2.setNumThreads(1)
n=sys.argv[1]; c=cv2.VideoCapture(f'/home/user/mlbb-clint-edit/_work/clips/{n}.mp4'); tm=255-track_mask(); tm=cv2.resize(tm,None,fx=.5,fy=.5,interpolation=cv2.INTER_NEAREST)
p=None; P=[]
while 1:
    ok,f=c.read()
    if not ok: break
    g=cv2.cvtColor(cv2.resize(f,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    if p is not None:
        a=cv2.goodFeaturesToTrack(p,500,.004,9,mask=tm); b,st,_=cv2.calcOpticalFlowPyrLK(p,g,a,None,winSize=(21,21),maxLevel=4)
        a2,s2,_=cv2.calcOpticalFlowPyrLK(g,p,b,None,winSize=(21,21),maxLevel=4); k=(st[:,0]&s2[:,0]).astype(bool)&(np.abs(a-a2).max((1,2))<.4)
        P.append(np.hstack([a[k,0],b[k,0]])*2+.5)
    p=g
np.save(f'{n}_trk.npy',np.array(P+[None],object)[:-1],allow_pickle=True); print(n,len(P),np.median([len(q) for q in P]))
