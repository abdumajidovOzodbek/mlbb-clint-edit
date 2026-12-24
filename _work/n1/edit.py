# edit.py out.mp4 W H f0 f1 three_dir : renders video frames f0..f1
import sys,os,cv2,math,numpy as np,subprocess
R0='/tmp/claude-0/s/865274369941/scratchpad/n1/'; sys.path.insert(0,R0+'b')
out,W,H,F0,F1,TD=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
cv2.setNumThreads(1); K=H/1080.
def sm(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def oe(x,p=3): x=min(1,max(0,x)); return 1-(1-x)**p
# ---- gameplay time maps (monotone cubic through the beat points)
def pch(X,Y):
    X=np.array(X,float);Y=np.array(Y,float);h=np.diff(X);d=np.diff(Y)/h;m=np.zeros(len(X)); m[0]=d[0];m[-1]=d[-1]
    for i in range(1,len(X)-1): m[i]=0 if d[i-1]*d[i]<=0 else 3*(h[i-1]+h[i])/((2*h[i]+h[i-1])/d[i-1]+(h[i]+2*h[i-1])/d[i])
    def f(x):
        x=min(max(x,X[0]),X[-1]); i=min(len(h)-1,int(np.searchsorted(X,x,'right')-1)); t=(x-X[i])/h[i]; a=h[i]
        return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*a*m[i]+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*a*m[i+1]
    return f
F_=lambda g:(lambda t:float(g(t)))
GA=pch([0,.55,.95,1.41,1.87,2.33,2.79,3.25,3.70,4.17,4.45],[4.40,5.08,5.50,6.14,6.53,6.95,7.37,7.86,8.22,8.55,8.80])
GB=pch([15.20,15.24,15.50,15.76,16.24,16.72,17.02],[8.97,8.99,9.30,10.16,10.66,11.64,12.02])
GC=pch([16.98,17.33,17.65,18.10],[16.40,16.93,17.22,17.60])
GA,GB,GC=F_(GA),F_(GB),F_(GC)
cache={}
def gfr(n):
    if n not in cache:
        while len(cache)>14: cache.pop(next(iter(cache)))
        im=cv2.imread(f'{R0}gf/{n:05d}.jpg'); 
        if im is None: raise SystemExit(f'missing {n}')
        cache[n]=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA if W<im.shape[1] else cv2.INTER_LANCZOS4)
    return cache[n]
def game(fn,t):
    s=fn(t)*60; v=(fn(t+1/120)-fn(t-1/120))*60  # src frames per video frame
    n=int(math.floor(s)); fr=s-n
    if v>1.35:   # fast: shutter blur over the skipped frames
        k=max(2,int(round(v*.8))+1); I=[gfr(int(round(s+(j/(k-1)-.5)*v*.8))).astype(np.float32) for j in range(k)]; return sum(I)/k
    if v<.93 and .2<fr<.8:   # slow: flow in-between
        a,b=gfr(n),gfr(n+1); sc=480/W; ga,gb=[cv2.cvtColor(cv2.resize(x,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(a,b)]
        if np.abs(ga.astype(int)-gb).mean()<9:
            fl=cv2.DISOpticalFlow_create(1).calc(ga,gb,None); fl=cv2.resize(cv2.GaussianBlur(fl,(0,0),2),(W,H))/sc; y,x=np.mgrid[0:H,0:W].astype(np.float32)
            A=cv2.remap(a,x-fl[...,0]*fr,y-fl[...,1]*fr,1,borderMode=1); B=cv2.remap(b,x+fl[...,0]*(1-fr),y+fl[...,1]*(1-fr),1,borderMode=1)
            return A.astype(np.float32)*(1-fr)+B.astype(np.float32)*fr
    return gfr(int(round(s))).astype(np.float32)
STEP=int(os.environ.get('STEP','1'))
def three(sc,T,last):
    n=int(round(T*60)); n=min(last,max(0,n)); n-=n%STEP
    p=f'{TD}/{sc}/{n:05d}'
    if os.path.exists(p+'.exr'):
        os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
    im=cv2.imread(p+'.jpg')
    if im is None: im=cv2.imread(p+'.png')
    if im is None: raise SystemExit('missing '+p)
    return cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32) if im.shape[1]!=W else im.astype(np.float32)
# ---- transforms
def warp(im,z=1,dx=0,dy=0,rot=0,c=(.5,.5),b=cv2.BORDER_REFLECT_101):
    M=cv2.getRotationMatrix2D((c[0]*W,c[1]*H),rot,z); M[0,2]+=dx*K;M[1,2]+=dy*K; return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC if z>1.02 else cv2.INTER_LINEAR,borderMode=b)
def radial(im,a,c=(.5,.5),n=14):
    if a<.004: return im
    o=np.zeros_like(im)
    for i in range(n): o+=warp(im,1+a*i/(n-1),c=c)
    o/=n
    if a*W/2/n>3:   # second fine pass removes the stepping
        q=np.zeros_like(im)
        for i in range(6): q+=warp(o,1+a/(n-1)*i/6,c=c)
        o=q/6
    return o
def direc(im,L,ang,n=15):
    if L<2: return im
    o=np.zeros_like(im); a=math.radians(ang)
    for i in range(n): u=(i/(n-1)-.5)*L; o+=warp(im,1,math.cos(a)*u,math.sin(a)*u)
    o/=n
    if L*K/n>3:
        q=np.zeros_like(im)
        for i in range(6): u=(i/6-.42)*L/(n-1); q+=warp(o,1,math.cos(a)*u,math.sin(a)*u)
        o=q/6
    return o
def split(im,d,ang=0):
    a=math.radians(ang); o=im.copy(); o[...,2]=warp(im,1,math.cos(a)*d,math.sin(a)*d)[...,2]; o[...,0]=warp(im,1,-math.cos(a)*d,-math.sin(a)*d)[...,0]; return o
def wave(im,a,ph=0,f=2.2,vert=False):
    y,x=np.mgrid[0:H,0:W].astype(np.float32)
    if vert: y2=y+a*K*np.sin(x/W*6.283*f+ph); return cv2.remap(im,x,y2,1,borderMode=cv2.BORDER_REFLECT_101)
    return cv2.remap(im,x+a*K*np.sin(y/H*6.283*f+ph),y,1,borderMode=cv2.BORDER_REFLECT_101)
def tiles(im,off,vert=False):
    o=int(off*(H if vert else W)); big=np.concatenate([im,cv2.flip(im,0 if vert else 1)],0 if vert else 1); big=np.roll(big,-o,0 if vert else 1); return big[:H,:W]
# ---- looks
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=1-np.clip(((xx/W-.5)**2*1.15+(yy/H-.5)**2*1.0)-.10,0,1)[...,None]
def bloom(im,th,k,s=(6,22,60)):
    q=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA); l=q.max(2,keepdims=True); q=q*np.clip((l-th)/(255-th),0,1); o=0
    for x,w in zip(s,(.5,.32,.18)): o=o+cv2.GaussianBlur(q,(0,0),x*K/4*2)*w
    o=cv2.resize(o,(W,H)); return 255-(255-np.clip(im,0,255))*(255-np.clip(o*k,0,255))/255
def grade3(im,ex=1.0):
    x=np.clip(im*ex*1.12,0,255)/255; q=np.clip(x[...,1]-np.maximum(x[...,0],x[...,2]),0,1); x[...,0]+=q*.95; x[...,1]-=q*.30; g=x@np.array([.11,.59,.30],np.float32); g=g[...,None]
    x=g+(x-g)*1.16; x=np.clip(x,0,1); c=x*x*(3-2*x); x=x*.42+c*.58
    x=x+np.array([.030,.004,-.012],np.float32)*(1-g)**2*1.0; x=x*(1-(1-VG)*.85); return bloom(np.clip(x*255,0,255),178,.80)
def gradeg(im):
    x=np.clip(im/255,0,1); bl=cv2.GaussianBlur(x,(0,0),1.1*K); x=np.clip(x+(x-bl)*.42,0,1); g=(x@np.array([.11,.59,.30],np.float32))[...,None]
    x=g+(x-g)*1.14; c=x*x*(3-2*x); x=np.clip(x*.60+c*.40,0,1); x=x+np.array([.016,0,-.008],np.float32)*(1-g)**2; x=x*(1-(1-VG)*.85); return bloom(np.clip(x*255,0,255),205,.55)
def dec(t,t0,tau): return math.exp(-(t-t0)/tau) if t>=t0-1e-6 else 0
rng=np.random.default_rng(1)
def bolt(im,x0,y0,x1,y1,a,seed):
    r=np.random.default_rng(seed); ov=np.zeros((H,W),np.uint8)
    def go(p,q,w,d):
        P=[np.array(p,float),np.array(q,float)]
        for k in range(6):
            Q=[P[0]]
            for u,v in zip(P,P[1:]): m=(u+v)/2; n=np.array([-(v-u)[1],(v-u)[0]]); Q+=[m+n*r.uniform(-.24,.24),v]
            P=Q
        cv2.polylines(ov,[np.int32(P)],False,255,max(1,int(w*K)),cv2.LINE_AA)
        if d:
            for _ in range(4): i=r.integers(8,len(P)-12); L=np.linalg.norm(np.subtract(q,p))*r.uniform(.2,.4); an=math.atan2(*(np.subtract(q,p)[::-1]))+r.uniform(-.9,.9); go(P[i],P[i]+L*np.array([math.cos(an),math.sin(an)]),w*.45,d-1)
    go((x0*W,y0*H),(x1*W,y1*H),7,2); o=ov.astype(np.float32)
    g=cv2.GaussianBlur(o,(0,0),10*K)*2.2+cv2.GaussianBlur(o,(0,0),34*K)*3; return np.clip(im+(o[...,None]*np.array([1,1,1])+g[...,None]*np.array([1,.72,.42]))*a,0,255).astype(np.float32)
HB=(.56,.56)
def frame(f):
    t=f/60.
    if t<4.395:                                   # 1 gameplay
        im=gradeg(game(GA,t)); p=0
        for b,a in((.95,.05),(1.87,.10),(2.79,.07),(3.25,.06),(3.70,.09),(4.17,.05)): p=max(p,a*dec(t,b,.10))
        z=1.0+.05*sm(t/4.3)+p; sh=0
        for b,a in((1.87,16),(3.70,12)): sh+=a*dec(t,b,.06)
        im=warp(im,z,sh*math.sin(f*2.7),sh*math.cos(f*3.3),c=HB)
        for b,a in((1.87,.10),(3.70,.08)): im=radial(im,a*dec(t,b,.045),HB)
        if t<.35: im=radial(im,.35*(1-oe(t/.35)),HB)*(.55+.45*oe(t/.30,2))
        u=(t-4.27)/.115
        if u>0: u=min(1,u); im=radial(warp(im,1-.42*u*u,c=HB),.55*u,HB,20)*(1+.35*u)
        return im
    if t<15.235:                                  # 2 3D fight
        T=t-4.40; raw=three('fight',T,653); ex=1.0
        for b,a in((2.09,.25),(5.07,.25)): ex+=a*dec(T,b,.045)
        im=grade3(raw,ex)
        if T<.22: im=radial(im,.42*(1-oe(T/.22)),n=20)
        for b,a,c in((2.09,.22,(.47,.62)),(5.07,.34,(.5,.55))): im=radial(im,a*dec(T,b,.06),c,18)
        for b in(3.08,3.83,4.42): im=radial(im,.10*dec(T,b,.04)); im=split(im,7*dec(T,b,.05)) if 0<=T-b<.12 else im
        for b in(2.09,5.07):
            if 0<=T-b<.30: im=split(im,16*dec(T,b,.09),20)
        if abs(T-5.07)<.008: im=255-cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)[...,None].astype(np.float32)*np.ones(3,np.float32); im=np.clip((im-70)*1.7,0,255)   # one impact frame
        if t>15.19: im=direc(im,260,70)*1.25
        return im
    if t<17.0:                                    # 3 kills
        im=gradeg(game(GB,t)); z=1+1.9*(1-oe((t-15.24)/.32,3.2)); p=0
        for b,a in((15.76,.09),(16.24,.05),(16.72,.10)): p=max(p,a*dec(t,b,.10))
        sh=20*dec(t,15.24,.08)+10*dec(t,15.76,.06)+10*dec(t,16.72,.06)
        im=warp(im,z*(1+p),sh*math.sin(f*2.7),sh*math.cos(f*3.3),c=HB if z<1.2 else (.57,.52)); im=radial(im,.40*(1-oe((t-15.24)/.30)),HB,18)
        for b in(15.76,16.72): im=radial(im,.10*dec(t,b,.045),HB)
        if t>16.965: im=direc(im,380*sm((t-16.95)/.05),0,20)
        return np.clip(im*(1+.5*dec(t,15.24,.05)),0,255)
    if t<18.05:
        im=gradeg(game(GC,t)); p=.10*dec(t,17.33,.10); im=warp(im,1.02+p+.04*sm((t-17)/1),c=(.555,.50))
        if t<17.035: im=direc(im,380*(1-sm((t-17.0)/.05)),0,20)
        im=radial(im,.12*dec(t,17.33,.05),(.55,.4)); 
        if t>17.86: a=sm((t-17.86)/.18); im=im*(1-a)+pose1(f)*a
        return im
    if t<22.90:
        im=pose1(f)
        if t>22.50:                               # lightning strike, smoke wipe into pose 2
            u=(t-22.50)/.40; c=(.47,.17); y=(yy/H-c[1])*9/16; x=xx/W-c[0]; r=np.sqrt(x*x+y*y)
            nz=cv2.resize(NZ,(W,H)); m=np.clip((u*1.30-.12-r+nz*.10)/.16,0,1); m=(m*m*(3-2*m))[...,None]; edge=(4*m*(1-m))**1.5; b=pose2(f)
            im=im*(1-m)+b*m+edge*np.array([255,190,90],np.float32)*.9
        if 22.38<t<22.62 : im=bolt(im,.30,-.05,.47,.17,1.0 if f%4<3 else .25,f//4); im=np.clip(im*(1+.8*dec(t,22.40,.04)),0,255)
        return im
    return pose2(f)
NZ=sum(cv2.resize(np.random.default_rng(i).normal(0,1,(9*2**i,16*2**i)).astype(np.float32),(480,270),interpolation=cv2.INTER_CUBIC)*.45**i for i in range(4))
def pose1(f):
    t=f/60.; T=t-17.95; im=three('pose1',T,299); ex=1+.45*dec(t,20.60,.07)
    if 20.20<=t<20.40: return np.zeros((H,W,3),np.float32)
    im=grade3(im,ex*1.05)
    for b,d,v in((19.18,1,False),(19.41,-1,True),(19.64,-1,False),(19.87,1,True)):
        if 0<=t-b<.10: u=oe((t-b)/.10); im=tiles(im,(d*(u*2))%2,v); im=direc(im,240*(1-u),90 if v else 0)
    for b in(20.67,21.00):
        if 0<=t-b<.05: im=direc(warp(im,1.05,18*(-1)**f,0),110,(f*77)%180)
    for b in(21.13,21.33):
        u=t-b
        if 0<=u<.075: im=wave(im,150*(1-u/.075),f*1.3,1.6,vert=b>21.2)
        if .0167<u<.034: im=cv2.flip(im,1)
    if 21.76<t<21.88: im=direc(im,330*math.sin((t-21.76)/.12*math.pi),0,20)
    for b in(18.25,18.72,20.60,22.15): im=warp(im,1+.05*dec(t,b,.09),c=(.45,.45))
    return im
def pose2(f):
    t=f/60.; T=t-22.55; 
    if t>=25.52:
        u=min(1,(t-25.52)/1.10); im=np.full((H,W,3),255,np.float32); k=np.clip(1.5-u*2.6+(yy/H)*.9,0,1)[...,None]; return im*k*(1-sm((u-.7)/.3))
    im=grade3(three('pose2',T,187),1.05+.5*dec(t,22.90,.10))
    if 23.4<=t<23.68: s=70*(1-(t-23.4)/.28); im=direc(warp(im,1.06,0,s*math.sin(f*2.2)),s*1.6,90)
    if 23.68<=t<24.5:
        a=1-(t-23.68)/.82; im=split(im,26*a*(.6+.4*math.sin(f*1.9)),0); g=warp(im,1+.14*a,c=(.47,.5)); im=im*(1-.28*a)+g*.28*a
    for b in(24.62,24.78):
        if 0<=t-b<.075: im=wave(im,170*(1-(t-b)/.075),f*1.1,1.4)
    if 24.70<=t<24.735: im=cv2.flip(im,0)
    for b in(22.98,23.21,24.10,24.95): im=warp(im,1+.045*dec(t,b,.09),c=(.47,.5))
    if t>25.18: u=(t-25.18)/.34; im=radial(warp(im,1+.25*u*u,c=(.47,.45)),.55*u*u,(.47,.45),20); im=im*(1-u*u)+255*u*u
    return im
if __name__=='__main__':
    if out.endswith('.jpg'):
        for f in [int(round(float(x)*60)) for x in os.environ['TS'].split(',')]: cv2.imwrite(out[:-4]+f'_{f:05d}.jpg',np.clip(frame(f),0,255).astype(np.uint8),[1,92])
        sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p']+(['-c:v','libx264','-preset',os.environ.get('PRE','veryfast'),'-crf',os.environ.get('CRF','17'),'-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv'])+[out],stdin=subprocess.PIPE)
    d=np.random.default_rng(F0)
    for f in range(F0,F1):
        im=frame(f); im=im+d.uniform(-.5,.5,im.shape[:2])[...,None]; p.stdin.write(np.clip(im+.5,0,255).astype(np.uint8).tobytes())
    p.stdin.close(); sys.exit(p.wait())
