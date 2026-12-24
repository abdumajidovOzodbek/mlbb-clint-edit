"""v4 renderer.  r4.py h stills OUT step..  | h one OUT step | h full F0 F1 OUT"""
import os,sys,time
import cv2,numpy as np
import r3; from r3 import W,H,U,BASE,SW,SH as SHH,soften,title,put,cl,io,sine,out5,noise,homo,huelut,g8,FT,F2,rays,lens
import plan4; from plan4 import *
Y0,Y1,X0,X1=26,866,60,1900
# ---------- look: black, blood orange and violet ----------
GS2=g8(huelut([(0,1.25),(16,1.22),(26,1.0),(36,.42),(80,.40),(92,.62),(105,.95),(125,1.12),(150,1.25),(179,1.25)])); GV2=g8(huelut([(0,1.12),(20,1.08),(36,.72),(80,.70),(95,.86),(110,1.0),(150,1.08),(179,1.12)]))
GB2=g8(huelut([(0,1.45),(14,1.40),(24,.35),(30,.05),(125,.05),(140,.7),(160,1.3),(179,1.45)])); HL2=np.pad(((np.arange(180)+huelut([(0,-1),(20,-3),(30,0),(45,14),(80,24),(95,12),(112,6),(128,4),(150,0),(179,0)]))%180).round(),(0,76)).astype('uint8')
x=np.arange(256)/255.; cv=x+1.75*(x-.40)*x*(1-x); cv=np.clip((cv-.022)/.985,0,1); sh,hi=(1-x)**3*x*2.6,x**2
TONE=(np.dstack([np.clip(cv+.075*sh-.030*hi,0,1),np.clip(cv-.030*sh+.002*hi,0,1),np.clip(cv+.030*sh+.030*hi,0,1)])*255).round().astype('uint8')
def grade(im,brk):
    im=cv2.addWeighted(im,1.45,cv2.GaussianBlur(im,(0,0),1.6),-.45,0)
    lo=cv2.resize(cv2.GaussianBlur(cv2.resize(im,None,fx=.0625,fy=.0625,interpolation=cv2.INTER_AREA),(0,0),3),(im.shape[1],im.shape[0])); im=cv2.addWeighted(im,1.20,lo,-.20,0); im=cv2.subtract(im,cv2.convertScaleAbs(cv2.subtract(lo,(128,124,122,0)),alpha=.23))
    h,s,v=cv2.split(cv2.cvtColor(im,cv2.COLOR_BGR2HSV)); s=cv2.multiply(s,cv2.LUT(h,GB2 if brk else GS2),scale=1/128); v=cv2.multiply(v,cv2.LUT(h,GV2),scale=1/128 if not brk else .86/128)
    im=cv2.LUT(cv2.cvtColor(cv2.merge([cv2.LUT(h,HL2),s,v]),cv2.COLOR_HSV2BGR),TONE)
    q=cv2.resize(im,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA); m=cv2.convertScaleAbs(cv2.subtract(cv2.max(cv2.max(q[...,0],q[...,1]),q[...,2]),180),alpha=3.2)
    q=cv2.multiply(q,cv2.merge([m]*3),scale=1/255); gl=cv2.addWeighted(cv2.GaussianBlur(q,(0,0),3),.18,cv2.GaussianBlur(q,(0,0),17),.24,0); return cv2.add(im,cv2.resize(gl,(im.shape[1],im.shape[0])))
r3.src=src; r3.grade=grade; rd=r3.Src()
# ---------- camera ----------
TI,TO=.24,.13
def cam(s,u):
    n,kk=s['n'],s['k']; T=(s['a']+u)*S; sg=s['sg']; k=(u-kk)*S if kk is not None else -9; big=s['big']; rank=s['clip']=='rank'; p0,p1,p2=(np.array(s[q],float) for q in('p0','p1','p2'))
    if 'z' in s: P=p0.copy(); z=s['z']+(s['z2']-s['z'])*(out5(u/n) if kk==0 else sine(u/n)); rot=0 if rank else sg*1.2*(2*u/n-1); yaw=0 if rank else sg*4*(2*u/n-1); pit=0
    else:
        w=min(2.3,kk) or 1; a=io((u-(kk-w+.15))/w) if kk>0 else 1.; b=sine((u-kk-.8)/max(.5,n-kk-.8)); pre=sine(u/kk) if kk>0 else 1
        P=p0+(p1-p0)*a+(p2-p1)*b; P=np.array([975+(P[0]-960)*(.74 if P[0]>960 else .42),430+(P[1]-430)*.75]); hold=out5(k/.30) if k>0 else 0
        z=1.20+.06*pre+.14*a+.09*hold-.20*b; rot=sg*(-3.2*(1-a)*pre+2.8*a*(1-1.7*b)); yaw=sg*(9*pre*(1-a)-7*a+11*b)*.8; pit=sg*3.4*(pre-a)
    g=s['a']+u; q=(g%4)*S; z+=.022*np.exp(-q/.12)*(1-np.exp(-q/.012)) if not rank else 0
    for j,ac in enumerate(s['acc']):                    # the off-beat funk kicks: hard zoom step and a tilt, alternating sides
        q=(u-ac)*S
        if q>=0: e=np.exp(-q/.085)*min(1,q/.010+.3); z+=.17*e; rot+=(1 if j%2 else -1)*sg*3.6*e; yaw+=(-1 if j%2 else 1)*sg*5*e
    dx=dy=0.
    if k>=0 and not rank:
        A=1.25 if big else .85; e=.82*np.exp(-k/.075)+.18*np.exp(-k/.28); r=min(1,k/.012); osc=np.cos(k*2*np.pi*13)
        dx=A*U*e*r*(70*sg*.75*osc+38*noise(0,T,19)); dy=A*U*e*r*(-70*.66*osc+38*noise(1,T,18)); rot+=A*4.4*e*noise(2,T,13)*r; yaw+=A*5.5*e*noise(3,T,11)*r; pit+=A*5.5*e*noise(4,T,11)*r; z+=A*(.46*np.exp(-k/.075)-.06*np.exp(-k/.2)*np.sin(k*15))
    if not rank: dx+=6*U*noise(0,T,1.3); dy+=7*U*noise(1,T,1.1); rot+=.5*noise(2,T,.8)
    if s['big'] and kk and -.45<k<0: q=(k+.45)/.45; dx+=13*U*q*noise(3,T,16); dy+=13*U*q*noise(4,T,16); z+=.16*q*q
    t=u*S; r=(n-u)*S
    for tr,q,i_ in((s['tr'],(1-cl(t/TI))**4 if t<TI else 0,1),(s['next'],(1-r/TO)**3 if r<TO else 0,-1)):
        if not tr or not q or tr=='glass' or rank and tr!='zoom': continue
        if tr in 'LR': P[0]-=i_*(1 if tr=='L' else -1)*340*q; z*=1+.45*q
        elif tr=='zoom': z*=1+(1.1 if i_==1 else 1.0)*q
        else: rot+=i_*30*q; z*=1+.95*q
    zz=max(z,1.19) if not rank else z; mx,my=W/BASE/zz/2+6,H/BASE/zz/2+2; y0,y1=(Y0,Y1) if not rank else (0,SHH-34); x0,x1=(X0,X1) if not rank else (0,SW)
    P=np.array([min(max(P[0],x0+mx),x1-mx) if 2*mx<x1-x0 else (x0+x1)/2,min(max(P[1],y0+my),y1-my) if 2*my<y1-y0 else (y0+y1)/2]); return P[0],P[1],zz,rot,yaw,pit,dx,dy
PT=np.float64([[W*.1,H*.1,1],[W*.9,H*.1,1],[W*.1,H*.9,1],[W*.9,H*.9,1],[W/2,H/2,1]]).T
def shoot(im,s,u):
    kb=s['k']; hot=kb is not None and 0<=(u-kb)*S<.3; sh=(.55 if hot else .95)/FPS/S; ua=max(0,u-sh/2); ub=min(s['n']-1e-4,u+sh/2)
    for c in ([kb] if kb is not None else [])+s['acc']:
        if u>=c-1e-6: ua=max(ua,min(c+1e-6,ub-1e-6))
        else: ub=min(ub,max(c-1e-6,ua+1e-6))
    H0,H1=homo(cam(s,ua)),homo(cam(s,ub)); q=H1@(np.linalg.inv(H0)@PT); q=q[:2]/q[2]; d=float(np.abs(q-PT[:2]).max())/U
    if d<7: return cv2.warpPerspective(im,homo(cam(s,u)),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    lo=1 if d<36 else 2 if d<150 else 4; N=min(int(np.ceil(d/(4 if lo==1 else 6))),140); w,h=W//lo,H//lo; D=np.diag([1/lo,1/lo,1]); acc=np.zeros((h,w,3),np.float32)
    for j in range(N): cv2.accumulate(cv2.warpPerspective(im,D@homo(cam(s,ua+(ub-ua)*(j+.5)/N)),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101),acc)
    acc=cv2.convertScaleAbs(acc,alpha=1/N); return cv2.resize(acc,(W,H),interpolation=cv2.INTER_CUBIC) if lo>1 else acc
# ---------- effects ----------
yy,xx=np.arange(H,dtype=np.float32)[:,None]/H,np.arange(W,dtype=np.float32)[None]/W
VG=np.dstack([(np.clip(1-.62*np.clip((xx-.5)**2*1.5+(yy-.48)**2*1.5,0,1)**1.05,0,1)*255).astype('uint8')]*3)
rg=np.random.default_rng(5); GR=[cv2.GaussianBlur(rg.normal(0,1,(H//2+64,W//2+64)).astype(np.float32),(0,0),.7) for _ in range(4)]
def grain(o,fi,a=4.):
    r=np.random.default_rng(fi); g=GR[fi%4]; y,x_=r.integers(0,64,2); g=cv2.resize(g[y:y+H//2,x_:x_+W//2]*a*1.9,(W,H)); g=cv2.merge([g]*3); return cv2.subtract(cv2.add(o,cv2.convertScaleAbs(np.maximum(g,0))),cv2.convertScaleAbs(np.maximum(-g,0)))
def split(o,c,dx=0):
    ch=list(cv2.split(o))
    for j,q in((2,1+c),(0,1-c)): ch[j]=cv2.warpAffine(ch[j],np.float32([[q,0,W/2*(1-q)+(dx if j else -dx)],[0,q,H/2*(1-q)]]),(W,H),borderMode=cv2.BORDER_REFLECT_101)
    return cv2.merge(ch)
def duo(o,inv,lo=70,hi_=150,col=(28,40,255)):          # impact frame: two tones only
    g=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY); g=np.clip((np.arange(256)-lo)*255./(hi_-lo),0,255).astype('uint8')[g]; g=cv2.bitwise_not(g) if inv else g; return cv2.merge([cv2.convertScaleAbs(g,alpha=c/255) for c in col])
def sparks(o,xy,k,seed,n=90,g=1.):
    r=np.random.default_rng(seed); a=r.uniform(0,2*np.pi,n); v=r.gamma(2.2,520,n)*U; life=r.uniform(.25,.95,n); q=np.zeros((H//2,W//2,3),np.uint8); d=2.6
    def pos(t): f=(1-np.exp(-d*t))/d; return xy[0]+np.cos(a)*v*f,xy[1]+np.sin(a)*v*f*.8-60*U*t+520*U*t*t
    X,Y=pos(k); X2,Y2=pos(max(0,k-.022)); e=np.clip(1-k/life,0,1)**.8
    for i in range(n):
        if e[i]>0: cv2.line(q,(int(X2[i]*8),int(Y2[i]*8)),(int(X[i]*8),int(Y[i]*8)),(int(40*e[i]),int(140*e[i]),int(255*e[i])),1+int(i%3==0)+int(i%11==0),cv2.LINE_AA,4)
    b=cv2.GaussianBlur(q,(0,0),5); return cv2.add(o,cv2.resize(cv2.add(cv2.convertScaleAbs(q,alpha=1.3*g),cv2.convertScaleAbs(b,alpha=1.4*g)),(W,H)))
class Glass:
    def __init__(s,seed,c):
        r=np.random.default_rng(seed); w,h=W//2,H//2; s.w,s.h=w,h; sub=cv2.Subdiv2D((-w,-h,3*w,3*h)); a=r.uniform(0,2*np.pi,62); R=(r.uniform(0,1,62)**1.35)*w*.72; c=(c[0]*w,c[1]*h)
        for A,q in zip(a,R): sub.insert((float(np.clip(c[0]+np.cos(A)*q,-w*.4,1.4*w)),float(np.clip(c[1]+np.sin(A)*q,-h*.4,1.4*h))))
        s.P=[]
        for f in sub.getVoronoiFacetList([])[0]:
            m=np.array(f,np.float32); A,q=cv2.intersectConvexConvex(m,np.float32([[0,0],[w,0],[w,h],[0,h]]))
            if q is None or A<40: continue
            q=q[:,0]; g=q.mean(0); d=(g-c)/w; s.P.append((q,g,d*r.uniform(1.0,2.3)+r.normal(0,.10,2),r.uniform(.6,3.2),r.uniform(-7,7,3)))
        s.P.sort(key=lambda p:p[3])
    def crack(s,o,a):
        m=np.zeros((s.h,s.w),np.uint8); [cv2.polylines(m,[(q*16).astype(int)],True,255,1,cv2.LINE_AA,4) for q,*_ in s.P]; m=cv2.resize(cv2.addWeighted(m,1,cv2.GaussianBlur(m,(0,0),2),.9,0),(W,H)); return cv2.add(o,cv2.merge([cv2.convertScaleAbs(m,alpha=a*c) for c in(1,.9,.95)]))
    def draw(s,o,old,k):
        im=cv2.resize(old,(s.w,s.h),interpolation=cv2.INTER_AREA); f=1.3*s.w; C_=np.zeros((s.h,s.w,3),np.uint8); A=np.zeros((s.h,s.w),np.uint8)
        for q,g,v,vz,om in s.P:
            t=k; an=om*t; Rx,_=cv2.Rodrigues(np.float64(an)); X=np.column_stack([q-g,np.zeros(len(q))])@Rx.T; ctr=np.array([g[0]-s.w/2+v[0]*s.w*t*1.5,g[1]-s.h/2+v[1]*s.w*t*1.5+.75*s.h*t*t*2,f-vz*s.w*.62*t]); X=X+ctr
            if X[:,2].min()<f*.12: continue
            p=np.float32(X[:,:2]/X[:,2:]*f+[s.w/2,s.h/2])
            if p[:,0].max()<0 or p[:,0].min()>s.w or p[:,1].max()<0 or p[:,1].min()>s.h: continue
            ex=np.array([[1,0,0],[0,1,0]])@Rx.T; M=np.column_stack([ex[0],ex[1],ctr-ex[0]*g[0]-ex[1]*g[1]]); HM=np.array([[f,0,s.w/2],[0,f,s.h/2],[0,0,1]])@M; m=np.zeros((s.h,s.w),np.uint8); cv2.fillConvexPoly(m,(p*16).astype(int),255,cv2.LINE_AA,4)
            x0,y0=np.maximum(p.min(0).astype(int)-2,0); x1,y1=np.minimum(p.max(0).astype(int)+3,[s.w,s.h]); T=np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]])
            z=cv2.warpPerspective(im,T@HM,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); lit=.75+.9*abs(Rx[0,2])+.6*max(0,Rx[1,2]); z=cv2.convertScaleAbs(z,alpha=lit,beta=12*lit)
            e=np.zeros((s.h,s.w),np.uint8); cv2.polylines(e,[(p*16).astype(int)],True,255,1,cv2.LINE_AA,4); z=cv2.add(z,cv2.merge([e[y0:y1,x0:x1]]*3)); mm=m[y0:y1,x0:x1]; a=cv2.merge([mm]*3); r_=C_[y0:y1,x0:x1]; r_[:]=cv2.add(cv2.multiply(r_,cv2.bitwise_not(a),scale=1/255),cv2.multiply(z,a,scale=1/255)); A[y0:y1,x0:x1]=np.maximum(A[y0:y1,x0:x1],mm)
        a=cv2.merge([cv2.resize(A,(W,H))]*3); return cv2.add(cv2.multiply(o,cv2.bitwise_not(a),scale=1/255),cv2.multiply(cv2.resize(C_,(W,H),interpolation=cv2.INTER_CUBIC),a,scale=1/255))
GL={0:Glass(3,(.5,.5)),8:Glass(9,(.45,.52))}; LAST={}
def num3(o,n,k,al,cx,cy,sc=1.):                         # 3D gold number (Blender), slams in and settles
    p=f'r3d/N{n:02d}_{min(int(k*FPS+1e-3),11):02d}.png'; im=cv2.imread(p,-1) if os.path.exists(p) else None
    if im is None: put(o,title(f'{n:02d}',int(230*U),0,FT),cx,cy,1+1.4*np.exp(-k/.035),al); return
    q=sc*(1+1.5*np.exp(-k/.032)+.05*k)*1.15; im=cv2.resize(im,None,fx=q,fy=q,interpolation=cv2.INTER_CUBIC if q>1 else cv2.INTER_AREA); h,w=im.shape[:2]; X,Y=int(cx-w/2),int(cy-h/2); x0,y0,x1,y1=max(X,0),max(Y,0),min(X+w,W),min(Y+h,H); p=im[y0-Y:y1-Y,x0-X:x1-X].astype(np.float32); p[...,0]*=.38; p[...,1]*=.86; p[...,:3]=np.minimum(p[...,:3]*1.08,255)
    a=p[...,3:]/255*al; g=cv2.GaussianBlur(a,(0,0),16*U); g=g[...,None] if g.ndim==2 else g; r=o[y0:y1,x0:x1]; r[:]=(r*(1-.55*g)*(1-a)+p[...,:3]*a).clip(0,255)
def bars(o,a):
    b=int(H*.115*a)
    if b>0: o[:b]=0; o[H-b:]=0
    return o
def slam(o,t,size,cx,cy,k,al=1,trk=0,font=FT): put(o,title(t,int(size),trk,font),cx,cy,1+.9*np.exp(-k/.035)+.03*k,al*cl(k/.03),0,int(26*U*np.exp(-k/.05)))
F3={'A':0,'B':131,'C':218,'D':1605}; NF={'A':131,'B':87,'C':44,'D':179}
def load3(sh,i):
    i=min(max(i,0),NF[sh]-1); d='r3up' if os.path.exists(f'r3up/{sh}_{i:04d}.jpg') else 'r3d'; j=i
    p=lambda j:f'r3up/{sh}_{j:04d}.jpg' if d=='r3up' else f'r3d/{sh}_{j:04d}.png'
    while j>0 and not os.path.exists(p(j)): assert sys.argv[2]!='full',(sh,i); j-=1
    im=cv2.imread(p(j)); im=np.zeros((720,1280,3),np.uint8) if im is None else im
    o=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC) if im.shape[0]!=H else im; q=cv2.resize(o,(W//8,H//8),interpolation=cv2.INTER_AREA); q=cv2.subtract(q,(150,150,150,0)); return cv2.add(o,cv2.resize(cv2.addWeighted(cv2.GaussianBlur(q,(0,0),4),.5,cv2.GaussianBlur(q,(0,0),18),.8,0),(W,H)))
def muzzle(o,k,cx,cy):                                  # burst of fire out of the barrel
    w,h=W//4,H//4; X=(xx*W/4)[:, ::4]-cx*w; Y=(yy*H/4)[::4]-cy*h; r=np.sqrt(X*X+Y*Y)+1; th=np.arctan2(Y,X); rr=np.random.default_rng(int(k*FPS)+77); lob=sum(rr.uniform(.1,.5)*np.cos(m*th+rr.uniform(0,6.28)) for m in(5,9,14,23,31)); R=h*(.26+1.05*min(1,k/.04))*np.exp(-k/.11)*(1+.42*lob); f=np.clip(1-r/np.maximum(R,1),0,1)**.7; st=np.clip(1-np.abs(Y)/(2.2+4*np.exp(-k/.05)),0,1)*np.exp(-np.abs(X)/(w*.45))*np.exp(-k/.09)
    q=np.dstack([f**4*1.0+st*.9,f**2.6*1.0+st*.6,f**1.5*1.35+st*1.0]); gl=np.exp(-r/(h*.7))[...,None]*np.array([.12,.32,.9])*np.exp(-k/.13); return cv2.add(o,cv2.resize(((q+gl)*255).clip(0,255).astype(np.uint8),(W,H),interpolation=cv2.INTER_CUBIC))
def intro(fi):
    b=fi/FPS/S; sh='A' if fi<131 else 'B' if fi<218 else 'C'
    for j,(a,e,c,t0,t1,p) in enumerate(FL):             # subliminal flashes of the fight
        if a<=b<e:
            q=(b-a)/(e-a); i=int(((t0+(t1-t0)*q)-OFF[c])*FPS); im=rd.fr(c,i,True); z=1.55+.35*q; P=(975+(p[0]-960)*.8,430+(p[1]-430)*.8); o=cv2.warpPerspective(im,homo((P[0],min(P[1],480),z,(-1)**j*5,0,0,0,0)),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
            o=cv2.addWeighted(duo(o,j%2==1 and q<.34,45,190),.62,o,.55,0); o=split(o,.012,18*U*(1-q)); return bars(grain(cv2.multiply(o,VG,scale=1/255),fi,9),1)
    o=load3(sh,fi-F3[sh])
    if sh=='A' and (b<3 or b>=7): o=cv2.warpAffine(o,np.float32([[1,0,-W*(.13 if b<3 else .16)],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    for h_,g in((0,1),(2,.7),(4,1),(6,.7),(8,1),(11,.8),(12,1),(16,.8)):
        k=(b-h_)*S
        if 0<=k<.22: e=np.exp(-k/.055); q=1+.05*g*e; o=cv2.warpAffine(o,np.float32([[q,0,W/2*(1-q)+10*U*g*e*noise(0,b,9)],[0,q,H/2*(1-q)+14*U*g*e]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101); o=split(o,.007*g*e); o=cv2.convertScaleAbs(o,alpha=1+.35*g*e)
    if b>=19 and sh=='B':
        k=(b-19)*S; o=muzzle(o,k,.468,.83)
        if k<1.5/FPS: o=duo(cv2.convertScaleAbs(o,alpha=1.2),False,60,170,(210,235,255))
    for t,a,e,cx,cy in(('6 BULLETS',0,2.9,.815,.50),('14 KILLS',8,10.9,.815,.50)):
        if a<=b<e and (t[0]=='6' or b>=8): slam(o,t,158*U,W*cx,H*cy,(b-a)*S+.012,cl((e-b)*S/.06))
    if sh=='C':
        o=cv2.multiply(o,VG,scale=1/255)
        if 20.35<=b<23.3: slam(o,'TOO SLOW',128*U,W*.70,H*.78,(b-20.35)*S+.012,cl((23.3-b)*S/.06))
        if fi>=259: o=GL[0].crack(cv2.convertScaleAbs(o,alpha=1.15),.9)
    return bars(grain(o,fi,7),1)
def lastof(j):                                          # picture that shatters
    if j not in LAST:
        LAST[j]=GL[0].crack(load3('C',43),.6) if j==0 else game(round(SH[j]['a']*S*FPS)-1,False)
    return LAST[j]
def game(fi,ov=True):
    b=fi/FPS/S; s,u=seg(b); kk=s['k']; k=(u-kk)*S if kk is not None else -9; big=s['big']; rank=s['clip']=='rank'; brk=bool(big and s['num'] and k<-1e-6)
    o=shoot(rd.get(s,u,brk),s,u); nf=int(k*FPS+1e-3) if k>=0 else -1
    if not rank: o=lens(o)
    e=float(np.exp(-k/.07)) if k>=0 and not rank else 0.; ea=max([float(np.exp(-(u-a)*S/.05)) for a in s['acc'] if u>=a]+[0.])
    if e>.05 or ea>.05: o=rays(o,max(.17*e if big else .11*e,.05*ea)); o=split(o,max((.017 if big else .011)*e,.008*ea),(14*U*e if big else 0))
    o=cv2.multiply(o,VG,scale=1/255)
    if ea>.05: o=cv2.convertScaleAbs(o,alpha=1+.14*ea)
    if brk: o=cv2.convertScaleAbs(o,alpha=.82+.14*sine(u/kk))
    if s['num'] and k>=0:
        if big and nf<4: o=duo(o,True,40,150,(20,30,255)) if nf<2 else duo(o,False,70,165,(225,240,255))
        elif not big and nf<2: o=cv2.addWeighted(duo(o,False,60,190,(30,70,255)),.75,o,.5,0)
    elif s['clip']=='base' and kk==0 and nf<3 and s['a']==136: o=cv2.convertScaleAbs(o,alpha=1.5,beta=40)
    if not ov: return o
    if s['num'] and k>=0:
        H_=homo(cam(s,u)); q=H_@np.array([s['p1'][0]*2,s['p1'][1]*2,1.]); q=q[:2]/q[2]
        if k<.95 and nf>=2: o=sparks(o,q,k,s['num'],130 if big else 70)
        c=cam(s,u); rem=(s['n']-u)*S; num3(o,s['num'],k,cl(rem/.07),W*.835+c[6]*.4,H*.775+c[7]*.4,1.28)
    j=s['i']
    if s['tr']=='glass' and u*S<.62: o=GL[j].draw(o,lastof(j),u*S+.012)
    if rank and k>=.10: slam(o,'14 / 2 / 5',235*U,W*.735,H*.56,k-.10,1)
    if s['a']>=140: o=bars(o,out5((b-140)/3))
    elif b<26: o=bars(o,1-out5((b-24)*S/.22))
    return grain(o,fi)
def outro(fi):
    i=fi-F3['D']; b=fi/FPS/S; o=load3('D',i)
    for h_,g in((148,1.),(152,.7)):
        k=(b-h_)*S
        if k>=0: e=np.exp(-k/.07); o=split(cv2.convertScaleAbs(o,alpha=1+.5*g*e),.010*g*e); 
        if 0<=k<1.2 and g==1: o=sparks(o,(W*.5,H*.60),k,99,170,.9)
    o=cv2.multiply(o,VG,scale=1/255); t=(TOTAL-b)*S; o=cv2.convertScaleAbs(o,alpha=cl(t/.7)**1.3) if t<.7 else o; return bars(grain(o,fi,6),1)
def frame(fi): return intro(fi) if fi<262 else game(fi) if fi<F3['D'] else outro(fi)
if __name__=='__main__':
    m=sys.argv[2]
    if m=='stills':
        t0=time.time(); t=[]; q=[float(v) for v in sys.argv[4:]]
        for bt in q: im=cv2.resize(frame(round(bt*S*FPS)),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); cv2.putText(im,f'{bt:.1f}',(4,18),0,.55,(0,255,255),1,cv2.LINE_AA); t.append(im)
        print(f'{(time.time()-t0)/len(q)*1000:.0f} ms/frame')
        while len(t)%3: t.append(np.zeros_like(t[0]))
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(t[i:i+3]) for i in range(0,len(t),3)]),[1,92])
    elif m=='one': cv2.imwrite(sys.argv[3],frame(round(float(sys.argv[4])*S*FPS)),[1,92])
    else:
        with open(sys.argv[5],'wb') as F:
            for i in range(int(sys.argv[3]),int(sys.argv[4])): F.write(cv2.imencode('.jpg',frame(i),[1,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])[1])
