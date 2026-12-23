import cv2,numpy as np,sys,json
from plan import need
n=sys.argv[1]; R=np.load(f'{n}_xb.npy'); on=np.convolve((R>2).astype(int),np.ones(17,int),'same')[:len(R)]>0; nd=sorted(i for i in {i for (q,b),v in need().items() if q==n for i in v} if i<len(R) and on[i]); c=cv2.VideoCapture(f'/home/user/mlbb-clint-edit/_work/clips/{n}.mp4'); O={}; t=0
C=((1593,527),(1472,617),(1382,732),(1230,712)); th=np.radians(np.arange(0,360,3))
def sc(g,x,y,r,w):
    def s(q): X=(x+q*np.cos(th)).round().astype(int); Y=(y+q*np.sin(th)).round().astype(int); ok=(X>=0)&(X<1920)&(Y>=0)&(Y<870); return np.where(ok,g[Y.clip(0,887),X.clip(0,1919)],np.nan)
    d=np.max([s(r+k) for k in(-2,-1,0,1,2)],0)-.5*(s(r-w)+s(r+w)); return float(np.nanmean(np.clip(d,-20,20)))
while 1:
    ok,f=c.read()
    if not ok: break
    if on[t]:
        b=f.astype(np.float32); g=cv2.GaussianBlur(b[...,0]*.6+b[...,1]*.4,(0,0),1); q=[max(sc(g,x+a,y+e,r,9) for a in(-4,0,4) for e in(-4,0,4) for r in(133,137,141)) for x,y in C]; k=int(np.argmax(q)); x,y=C[k]
        kb=max((sc(g,x+d*np.cos(a),y+d*np.sin(a),r,6),d,a) for d in(110,125,140,150) for a in np.radians(np.arange(0,360,5)) for r in(44,46)); O[t]=(k,[round(v,1) for v in q],round(kb[0],1),int(x+kb[1]*np.cos(kb[2])),int(y+kb[1]*np.sin(kb[2])))
    t+=1
json.dump(O,open(f'{n}_ring.json','w')); print(n,len(O),[(i,O[i][0],max(O[i][1]),*O[i][2:]) for i in nd][::max(1,len(nd)//7)])
