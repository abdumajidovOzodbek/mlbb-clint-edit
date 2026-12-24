import cv2,numpy as np,sys,os
from hud import *; from fit import rect,mode
cv2.setNumThreads(1); HZ=.00063
CL='/home/user/mlbb-clint-edit/_work/clips/'
BRK={}
def path(n):
    br=[0]
    P=np.load(f'{n}_trk.npy',allow_pickle=True); pos=[np.zeros(2)]; last=np.zeros(2)
    for q in P:
        d=last
        if len(q)>40:
            c,k=mode(rect(q[:,:2],HZ)-rect(q[:,2:],HZ),.35)
            if k>max(20,.12*len(q)): d=c
            else: br.append(len(pos))
        else: br.append(len(pos))
        last=d; pos.append(pos[-1]+d)
    BRK[n]=br; return np.array(pos)                        # camera ground position; ground = rect(px)+pos
def plus(f):
    o=[]
    for x,y in((1388,530),(1298,695),(1550,440)):
        q=f[y-30:y+30,x-30:x+30].astype(int); o.append(((q[...,2]>190)&(q[...,1]>140)&(q[...,0]<130)).mean()>.45)
    return o
def popup(f):
    q=f[100:172,1644:1716].astype(int); a=cv2.warpPolar(f[86:186,1630:1730],(50,90),(50,50),50,cv2.WARP_POLAR_LINEAR)[:,40:46].astype(int); return ((a[...,2]>150)&(a[...,1]>120)&(a[...,2]-a[...,0]>30)).mean()>.45
def bann(f):
    q=cv2.cvtColor(f[156:188,885:1035],cv2.COLOR_BGR2HSV); return float(((q[...,0]>102)&(q[...,0]<126)&(q[...,1]>95)&(q[...,2]>45)&(q[...,2]<170)).mean())>.42
KEEP=('mega','k10','monster','legend2')
class Cleaner:
    def __init__(s,n,joy=True,banner=()):   # banner: list of (f0,f1) frames in which the kill banner stays
        s.n=n; c=cv2.VideoCapture(CL+n+'.mp4'); F=[]
        while 1:
            ok,f=c.read()
            if not ok: break
            F.append(f)
        s.F=F; s.pos=path(n); s.N=len(F); s.keep=banner; b=base(joy); s.b=b
        pl=np.array([plus(f) for f in F]); pp=np.array([popup(f) for f in F])
        k=np.ones(25,np.uint8)
        dl=lambda v:np.convolve(v.astype(int),np.ones(25,int),'same')>0; s.pl=np.array([dl(pl[:,i]) for i in range(3)]).T; s.pp=dl(pp) if n in('first','triple1') else np.zeros(len(F),bool)
        s.M={}; bn=np.array([bann(f) for f in F]); s.bn=np.convolve(bn.astype(int),np.ones(31,int),'same')>0; s.raw=bn
    def mask(s,t):
        kb=int(s.bn[t])*(2 if s.n in KEEP else 1); key=(kb,*s.pl[t],s.pp[t])
        if key not in s.M:
            m=s.b.copy()
            if kb<2: cv2.rectangle(m,(812,40),(1102,120),255,-1)
            if kb==1: cv2.rectangle(m,(745,50),(1175,264),255,-1)
            cv2.rectangle(m,(88,470),(545,545),255,-1)
            for on,(x,y) in zip(s.pl[t],((1388,530),(1298,695),(1550,440))):
                if on: cv2.circle(m,(x,y),48,255,-1)
            if s.pp[t]: cv2.circle(m,(1680,136),48,255,-1); cv2.rectangle(m,(1655,165),(1706,196),255,-1)
            s.M[key]=m
        return s.M[key]
    def clean(s,t,dbg=False):
        f=s.F[t]; m=s.mask(t); ys,xs=np.nonzero(m); P=np.stack([xs,ys],1).astype(np.float64)
        G=rect(P,HZ)+s.pos[t]; n=len(P); K=7; got=np.zeros((K,n,3),np.uint8); cnt=np.zeros(n,np.uint8)
        dist=np.abs(np.arange(s.N)-t); order=[]; acc=[]                                   # pick frames at distinct camera positions, nearest in time first
        for j in np.argsort(dist,kind='stable'):
            if dist[j]<8: continue
            if all(abs(j-a)>=13 for a in acc): acc.append(j)
            if len(acc)>70: break
        for j in acc:
            i=np.nonzero(cnt<K)[0]
            if len(i)<200: break
            R=G[i]-s.pos[j]; y=R[:,1]/(1-HZ*R[:,1]); w=1+HZ*y; mx=(R[:,0]*w+960).astype(np.float32); my=(y+444).astype(np.float32)
            ok=(mx>1)&(mx<SW-2)&(my>1)&(my<SH-2)&(w>0); xi=np.where(ok,mx,0).round().astype(int); yi=np.where(ok,my,0).round().astype(int); ok&=s.mask(j)[yi,xi]==0
            if not ok.any(): continue
            i=i[ok]; L=len(i); wd=4096; pad=(-L)%wd; a=np.pad(mx[ok],(0,pad)).reshape(-1,wd); b=np.pad(my[ok],(0,pad)).reshape(-1,wd)
            v=cv2.remap(s.F[j],a,b,cv2.INTER_LINEAR).reshape(-1,3)[:L]; got[cnt[i],i]=v; cnt[i]+=1
        fill=np.zeros((n,3),np.float32)
        for k in range(1,K+1):
            q=cnt==k
            if q.any(): fill[q]=np.median(got[:k,q],0)
        F2=f.astype(np.float32); hole=np.zeros((SH,SW),np.uint8); z=cnt==0; hole[ys[z],xs[z]]=255
        F2[ys,xs]=fill
        if z.any(): F2=pushpull(F2,hole)
        D=(f.astype(np.float32)-F2); D=pushpull(D,cv2.dilate(m,np.ones((5,5),np.uint8)))          # smooth light difference carried in from the rim
        out=np.clip(F2+D,0,255); a=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),np.uint8)),(0,0),1.5).astype(np.float32)[...,None]/255; a[m>0]=1
        out=(f*(1-a)+out*a).round().astype(np.uint8)
        g=np.zeros((SH,SW),np.uint8)                                                         # thin text: remove only the letters
        for (x0,y0,x1,y1),on in (((1470,12,1680,62),True),((1440,92,1630,152),s.pp[t]),((832,452,1082,536),None)):
            if on is False: continue
            q=cv2.cvtColor(f[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY); h=cv2.morphologyEx(q,cv2.MORPH_TOPHAT,np.ones((13,13),np.uint8)); k=((h>45)&(q>150)).astype(np.uint8)
            if on is None:
                if s.n not in('mega','unstop'): continue
                hs=cv2.cvtColor(f[y0:y1,x0:x1],cv2.COLOR_BGR2HSV); k&=(hs[...,1]<50)&(q>185)
                if not (k.sum()>900 and k[:,25:215].any(0).mean()>.62): continue
            g[y0:y1,x0:x1]|=cv2.dilate(k,np.ones((7,7),np.uint8))*255
        if g.any(): out=cv2.inpaint(out,g,4,cv2.INPAINT_TELEA)
        return (out,hole) if dbg else out
def pushpull(I,hole):
    w=(hole==0).astype(np.float32); lv=[]; I=I*w[...,None]
    while min(w.shape)>2:
        lv.append((I,w)); I=cv2.pyrDown(I); w=cv2.pyrDown(w)
        q=np.maximum(w,1e-6); I=I/q[...,None]; w=np.minimum(1,w*4); I=I*w[...,None]
    U=I/np.maximum(w,1e-6)[...,None]
    for I,w in reversed(lv):
        U=cv2.pyrUp(U,dstsize=(w.shape[1],w.shape[0])); U=I+U*(1-w[...,None])
    return U
if __name__=='__main__':
    import time
    n=sys.argv[1]; c=Cleaner(n); print(n,'path span',np.ptp(c.pos,0).round(),'plus',c.pl.sum(0),'pop',c.pp.sum())
    for t in map(int,sys.argv[2:]):
        t0=time.time(); o,h=c.clean(t,True); print(t,'hole %.3f of mask'%((h>0).sum()/(c.mask(t)>0).sum()),round(time.time()-t0,2),'s'); cv2.imwrite(f'c_{n}_{t}.jpg',np.vstack([o,cv2.addWeighted(c.F[t],1,cv2.merge([h,h*0,h]),.5,0)]),[1,92])
