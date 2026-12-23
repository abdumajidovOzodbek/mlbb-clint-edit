import cv2,numpy as np,sys,os,json
from fit import rect,mode; from clean import bann,BRK,path,plus,popup,pushpull,CL,HZ
cv2.setNumThreads(1); SW,SH=1920,888
def sh(*fs):
    m=np.zeros((SH,SW),np.uint8)
    for f in fs:
        if f[0]=='c': cv2.circle(m,f[1:3],f[3],255,-1)
        elif f[0]=='r': cv2.rectangle(m,f[1:3],f[3:5],255,-1)
        else: cv2.fillPoly(m,[np.array(f[1])],255)
    return cv2.dilate(m,np.ones((7,7),np.uint8))>0
c=lambda x,y,r:('c',x,y,r); r=lambda *a:('r',*a)
SHP=dict(mini=sh(r(70,0,362,284)),ic1=sh(c(393,75,30),c(393,135,30)),ic2=sh(c(393,195,30),c(399,262,24)),play=sh(c(125,332,34)),gold=sh(r(1704,2,1844,82)),
 r1=sh(c(1798,124,37)),r2=sh(c(1798,201,37)),r3=sh(c(1798,280,37)),r4=sh(c(1798,356,37),r(1738,345,1765,367)),ok=sh(c(1707,356,38)),arr=sh(r(1778,405,1826,472)),
 s1=sh(c(1632,524,78),r(1580,440,1680,470),r(1583,548,1688,624)),s2=sh(c(1472,617,74),r(1422,680,1522,714)),s3=sh(c(1382,781,74),r(1348,842,1416,880)),
 atk=sh(('p',[[1492,786],[1545,655],[1665,618],[1752,732],[1752,884],[1580,884]])),tw=sh(('p',[[1462,888],[1492,795],[1530,795],[1562,888]])),tw2=sh(('p',[[1655,640],[1705,610],[1765,625],[1760,690],[1735,700]])),
 joy=sh(c(363,697,192),c(330,735,170)),chat=sh(r(88,470,545,545)),
 b1=sh(c(976,791,49),r(934,836,1020,868)),b2=sh(c(1101,791,49),r(1058,836,1145,868)),b3=sh(c(1226,791,49),r(1182,836,1270,868)),home=sh(r(706,856,1214,876)),items=sh(r(870,676,1138,744)))
TH=float(os.environ.get('TH','13'))
DYN=dict(p0=sh(c(1388,530,46)),p1=sh(c(1298,695,46)),p2=sh(c(1550,440,46)),pop=sh(c(1680,136,48),r(1655,165,1706,196)))
class C2:
    def __init__(s,n,joy=True):
        s.n=n; v=cv2.VideoCapture(CL+n+'.mp4'); s.F=[]
        while 1:
            ok,f=v.read()
            if not ok: break
            s.F.append(f)
        F=s.F; s.N=len(F); s.pos=path(n); dl=lambda v:np.convolve(np.array(v,int),np.ones(25,int),'same')>0
        pl=np.array([plus(f) for f in F]); s.on={f'p{i}':dl(pl[:,i]) for i in range(3)}; s.on['pop']=dl([popup(f) for f in F]) if n in('first','triple1') else np.zeros(s.N,bool)
        s.fade()
        s.st={k:v for k,v in SHP.items() if k not in('joy','chat')}; s.b=np.any(list(s.st.values()),0); s.M={}; s.R={}; s.EX={}; s.bn=np.convolve(np.array([bann(f) for f in F],int),np.ones(31,int),'same')>0; b=np.array(BRK[n]); s.sec=np.array([np.sum(b<=t) for t in range(s.N)]); s.X={}
    def fade(s):                                     # half-faded "+" (numbers from pl.py)
        if s.n=='triple2':
            R=np.load('triple2_pl.npy'); s.on['p0']=s.on['p0']|(np.convolve(((R[:,0]>.2)&(R[:,1]>1.8)).astype(int),np.ones(37,int),'same')>0)[:s.N]
        s.ex={}; p=f'{s.n}_ring.json'                # aiming ring, its knob and the round X, frame by frame (from ring.py)
        if os.path.exists(p):
            J={int(k):v for k,v in json.load(open(p)).items()}; last=(-9,None)
            for t in sorted(J):
                k,q,kb,x,y=J[t]
                if max(q)<14: continue
                if kb>13: last=(t,(x,y))
                elif t-last[0]<25 and last[1] and t-1 in s.ex: x,y=last[1]
                else: x=y=0
                s.ex[t]=(((1593,527),(1472,617),(1382,732),(1230,712))[k],(x//4*4,y//4*4))
    def exs(s,t):
        if t not in s.ex: return {}
        (a,b),(x,y)=s.ex[t]; k=s.ex[t]
        if k not in s.EX: s.EX[k]=dict(xb=sh(c(1485,173,80)),ring=sh(c(a,b,150),*([c(x,y,60)] if x else [])))
        return s.EX[k]
    def key(s,t): return (*(bool(s.on[k][t]) for k in DYN),s.ex.get(t))
    def mask(s,t):
        k=s.key(t)
        if k not in s.M:
            m=s.b.copy()
            for q,(nm,v) in zip(k,DYN.items()):
                if q: m|=v
            for v in s.exs(t).values(): m|=v
            s.M[k]=m
        return s.M[k]
    def srcm(s,t):                                   # places in a donor frame that must not be copied from
        k=(s.key(t),bool(s.bn[t]))
        if k not in s.X:
            m=s.mask(t).copy(); m[:58]=1; m[36:124,806:1110]=1; m[500:,165:565]=1; m[465:550,85:550]=1
            if k[1]: m[40:262,735:1185]=1
            s.X[k]=m
        return s.X[k]
    def pts(s,t):                                    # per shape: hole pixels + a ring of visible pixels round it
        k=s.key(t)
        if k not in s.R:
            m=s.mask(t); o=[]; done=np.zeros_like(m); g=np.random.default_rng(0)
            for nm,v in [*s.st.items(),*[(a,b) for q,(a,b) in zip(k,DYN.items()) if q],*s.exs(t).items()]:
                w=cv2.dilate(v.astype(np.uint8),cv2.getStructuringElement(2,(29,29)))>0; h=((w&~m)|(v&~done)); done|=v; y,x=np.nonzero(h)
                if not len(y): continue
                q=(cv2.dilate(v.astype(np.uint8),cv2.getStructuringElement(2,(61,61)))>0)&~m
                if q.sum()<2500: q=(cv2.distanceTransform((~v).astype(np.uint8),cv2.DIST_L2,3)<130)&~m      # too little visible ground next to it: look further out
                ry,rx=np.nonzero(q); i=g.choice(len(ry),min(1500,len(ry)),False); o.append((nm,x,y,rx[i],ry[i]))
            s.R[k]=o
        return s.R[k]
    def mp(s,x,y,t,j):
        R=rect(np.stack([x,y],1).astype(np.float64),HZ)+s.pos[t]-s.pos[j]; yy=R[:,1]/(1-HZ*R[:,1]); w=1+HZ*yy; a=(R[:,0]*w+960).astype(np.float32); b=(yy+444).astype(np.float32)
        ok=(a>1)&(a<SW-2)&(b>1)&(b<SH-2)&(w>0); xi=np.where(ok,a,0).round().astype(int); yi=np.where(ok,b,0).round().astype(int); return a,b,ok&~s.srcm(j)[yi,xi]
    def smp(s,j,a,b):
        L=len(a); W=2048; p=(-L)%W; return cv2.remap(s.F[j],np.pad(a,(0,p)).reshape(-1,W),np.pad(b,(0,p)).reshape(-1,W),cv2.INTER_LINEAR).reshape(-1,3)[:L]
    def clean(s,t):
        f=s.F[t]; m=s.mask(t); F2=f.astype(np.float32); hole=np.zeros((SH,SW),np.uint8); K=7; rim=np.zeros((SH,SW),bool); keep=np.zeros((SH,SW),bool)
        cd=[]; 
        for j in np.argsort(np.abs(np.arange(s.N)-t),kind='stable'):
            if abs(j-t)>=8 and abs(int(s.sec[j])-int(s.sec[t]))<=1 and all(abs(j-a)>=11 for a in cd): cd.append(int(j))
        for nm,x,y,rx,ry in s.pts(t):
            I=f[ry,rx].astype(np.float32); sc=[]
            for j in cd:
                a,b,ok=s.mp(rx,ry,t,j)
                if ok.sum()<200 or ok.mean()<.35: continue
                d=I[ok]-s.smp(j,a[ok],b[ok]); d-=np.median(d,0); e=float(np.minimum(np.abs(d).mean(1),40).mean()); sc.append((e+.012*abs(j-t),e,j))
            sc.sort(); s.dbg=getattr(s,'dbg',{}); s.dbg[nm]=e0=round(min([q[1] for q in sc],default=99),1); sc=[q for q in sc if q[1]<min(TH,max(5.5,2.5*e0))]; n=len(x)
            if nm in('joy','chat') and e0>=TH: F2[y,x]=f[y,x]; rim[y,x]=True; keep[y,x]=True; continue           # see-through stick: better left alone than guessed
            got=np.zeros((K,n,3),np.uint8); cnt=np.zeros(n,int)
            for q,e,j in sc:
                if (cnt<K).sum()<20: break
                late=q>sc[0][0]*1.5+3
                i=np.nonzero(cnt<(1 if late else K))[0]
                if not len(i): break
                a,b,ok=s.mp(x[i],y[i],t,j)
                if not ok.any(): continue
                i=i[ok]; got[cnt[i],i]=s.smp(j,a[ok],b[ok]); cnt[i]+=1
            fl=np.zeros((n,3),np.float32)
            for k in range(1,K+1):
                q=cnt==k
                if q.any(): fl[q]=np.median(got[:k,q],0)
            z=cnt==0; F2[y,x]=fl; rim[y,x]=~z; hole[y[z],x[z]]=255
        if hole.any(): F2=pushpull(F2,hole)
        md=cv2.dilate(m.astype(np.uint8)*255,np.ones((5,5),np.uint8)); known=rim&(md==0); D=pushpull(f.astype(np.float32)-F2,np.where(known,0,255).astype(np.uint8))
        out=np.clip(F2+D,0,255); a=cv2.GaussianBlur(md,(0,0),2.5).astype(np.float32)[...,None]/255; a[m]=1; a[keep]=0
        out=(f*(1-a)+out*a).round().astype(np.uint8); g=np.zeros((SH,SW),np.uint8)
        for (x0,y0,x1,y1),on in (((1440,92,1630,152),s.on['pop'][t]),((832,452,1082,536),None),((88,470,545,560),'chat')):
            if on=='chat':
                if s.n in('triple2','first'):
                    q=f[y0:y1,x0:x1].max(2); h=cv2.morphologyEx(q,cv2.MORPH_TOPHAT,np.ones((11,11),np.uint8)); k=(h>38).astype(np.uint8); g[y0:y1,x0:x1]|=cv2.dilate(k,np.ones((5,5),np.uint8))*255
                continue
            if on is None and s.n not in('mega','unstop') or on is not None and not on: continue
            c0=f[y0:y1,x0:x1]; q=cv2.cvtColor(c0,cv2.COLOR_BGR2GRAY); h=cv2.morphologyEx(q,cv2.MORPH_TOPHAT,np.ones((13,13),np.uint8)); k=((h>45)&(q>150)).astype(np.uint8)
            if on is None:
                k&=(cv2.cvtColor(c0,cv2.COLOR_BGR2HSV)[...,1]<60)&(q>150)
                if not (k.sum()>700 and k[:,25:215].any(0).mean()>.55): continue
            g[y0:y1,x0:x1]|=cv2.dilate(k,np.ones((7,7),np.uint8))*255
        if g.any(): out=cv2.inpaint(out,g,4,cv2.INPAINT_TELEA)
        return out
if __name__=='__main__':
    import time
    n=sys.argv[1]; C=C2(n,n!='k10')
    for t in map(int,sys.argv[2:]): t0=time.time(); o=C.clean(t); print(n,t,round(time.time()-t0,2),{k:v for k,v in C.dbg.items() if k in('joy','chat','s1','s2','s3','atk','b1','b2','b3','items')}); cv2.imwrite(f'd_{n}_{t}.jpg',o,[1,92])
