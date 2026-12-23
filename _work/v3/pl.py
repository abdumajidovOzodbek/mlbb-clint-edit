import cv2,numpy as np,sys
from plan import need
n=sys.argv[1]; c=cv2.VideoCapture(f'/home/user/mlbb-clint-edit/_work/clips/{n}.mp4'); R=[]
yy,xx=np.mgrid[-30:30,-30:30]; arm=((abs(xx)<3)&(abs(yy)<12))|((abs(yy)<3)&(abs(xx)<12)); bg=(np.hypot(xx,yy)<26)&~(((abs(xx)<8)&(abs(yy)<18))|((abs(yy)<8)&(abs(xx)<18)))
while 1:
    ok,f=c.read()
    if not ok: break
    o=[]
    for x,y in((1388,530),(1298,695),(1550,440)):
        q=f[y-30:y+30,x-30:x+30].astype(float); L=q.mean(2); a,b=L[arm],L[bg]; o+=[((q[...,2]>190)&(q[...,1]>140)&(q[...,0]<130)).mean(), (a.mean()-b.mean())/(a.std()+b.std()+4)]
    R.append(o)
np.save(f'{n}_pl.npy',np.array(R)); R=np.array(R); dl=lambda v,k:np.convolve(v.astype(int),np.ones(k,int),'same')>0
nf=np.array(sorted({i for (q,b),v in need().items() if q==n for i in v if i<len(R)})); out=[]
for k in range(3):
    old=dl(R[:,2*k]>.45,25); new=old|dl((R[:,2*k]>.2)&(R[:,2*k+1]>1.8),37); d=nf[(new&~old)[nf]]; out.append((len(d),(int(d[0]),int(d[-1])) if len(d) else ''))
print(n,out)
