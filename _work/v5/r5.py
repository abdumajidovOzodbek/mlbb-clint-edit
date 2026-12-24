import cv2,numpy as np,sys,os,subprocess
from plan5 import *
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1 if 'full' in sys.argv else 3)
CL='/home/user/mlbb-clint-edit/_work/clips/'; PV=os.environ.get('PV')=='1'; OW,OH=(1280,720) if PV else (2560,1440); U=OW/2560; CH=OH; OH=round(OW*888/1920/2)*2; BAR=(CH-OH)//2   # whole recording stays visible, slim cinema bars top and bottom
FULLW=('first0','base','rank')
class Src:                                   # source frames; full quality uses the pre-made 2x files in up/
    def __init__(s): s.c={}; s.v={}
    def raw(s,n,i):
        k=(n,i)
        if k not in s.c:
            v=s.v.get(n)
            if v is None: v=s.v[n]=[cv2.VideoCapture(CL+n+'.mp4'),-1]
            if i!=v[1]:
                if 0<=i-v[1]<40:
                    while v[1]<i: v[0].grab(); v[1]+=1
                else: v[0].set(1,i); v[1]=i
            ok,f=v[0].read(); v[1]+=1; assert ok,(n,i)
            s.c[k]=f
            for q in list(s.c)[:-6]: del s.c[q]
        return s.c[k]
    def img(s,n,i,bx):                          # -> image, scale vs source, x0,y0
        return s.raw(n,i),1.,0,0   # untouched recording
        k=('u',n,i)
        if k not in s.c:
            f=cv2.imread(f'up/{n}_{i:04d}.jpg'); assert f is not None,(n,i); s.c[k]=f
            for q in list(s.c)[:-6]: del s.c[q]
        return s.c[k],2.,bx[0],bx[1]
BX={id(s):box(s) for s in SH}
DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def flow(a,b):
    q=.5 if a.shape[1]<2000 else .25; f=lambda x:cv2.cvtColor(cv2.resize(x,None,fx=q,fy=q,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    return DIS.calc(f(a),f(b),None),q
def frame(rd,n,t,bx):                           # in-between frame; where the motion cannot be trusted keep the real nearest frame (no mush)
    i=int(np.floor(t)); u=t-i; a,sc,x0,y0=rd.img(n,i,bx)
    if u<.08: return a,sc,x0,y0
    b=rd.img(n,i+1,bx)[0]
    if u>.92: return b,sc,x0,y0
    f,q=flow(a,b); g,_=flow(b,a); h,w=f.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    gb=cv2.remap(g,X+f[...,0],Y+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); e=np.linalg.norm(f+gb,axis=2)
    bad=cv2.GaussianBlur((e>1.2+.08*np.linalg.norm(f,axis=2)).astype(np.float32),(0,0),2.5); bad=np.clip(bad*2.2,0,1)
    H,W=a.shape[:2]; F=cv2.resize(f,(W,H))/q; G=cv2.resize(g,(W,H))/q; bad=cv2.resize(bad,(W,H)); XX,YY=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
    A=cv2.remap(a,XX-u*F[...,0],YY-u*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); B=cv2.remap(b,XX-(1-u)*G[...,0],YY-(1-u)*G[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    m=cv2.addWeighted(A,1-u,B,u,0); near=a if u<.5 else b
    return cv2.blendLinear(m,near,1-bad,bad),sc,x0,y0
# ---- look: stay close to the game, just richer ----
x=np.arange(256)/255.; c=x+.075*np.sin((x-.5)*2*np.pi)*.62*(x*(1-x)*4)**.35; c=np.clip(c,0,1)**.95
TB=(np.clip(c*.985+.010*(1-x),0,1)*255).astype('uint8'); TG=(np.clip(c*.995,0,1)*255).astype('uint8'); TR=(np.clip(c*1.0-.006*(1-x)+.012*x*x,0,1)*255).astype('uint8'); TONE=np.dstack([TB,TG,TR])
hh=np.arange(180); gw=np.exp(-((hh-58)/20.)**2); rw=np.exp(-((np.minimum(hh,180-hh))/14.)**2)
HS=np.clip(128*(1.04-.20*gw+.07*rw),0,255).astype('uint8'); HL=np.clip(hh+7*np.exp(-((hh-60)/18.)**2),0,179).astype('uint8'); HV=np.clip(128*(1-.07*gw),0,255).astype('uint8'); pad=lambda a:np.pad(a,(0,76),mode='edge')
yy,xx=np.mgrid[0:OH,0:OW].astype(np.float32); VIG=1-.20*np.clip(((xx/OW-.5)**2*1.5+(yy/OH-.5)**2*1.9)*1.55-.12,0,1); VIG=cv2.merge([VIG]*3); del xx,yy
def grade(im,ui=False):
    im=cv2.addWeighted(im,1.28,cv2.GaussianBlur(im,(0,0),1.7*U*1.6),-.28,0)
    if ui: return im
    lo=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(OW//16,OH//16),interpolation=cv2.INTER_AREA),(0,0),4),(OW,OH)); im=cv2.addWeighted(im,1.10,lo,-.10,0)
    h,s,v=cv2.split(cv2.cvtColor(im,cv2.COLOR_BGR2HSV)); s=cv2.multiply(s,cv2.LUT(h,pad(HS)),scale=1/128); v=cv2.multiply(v,cv2.LUT(h,pad(HV)),scale=1/128); im=cv2.cvtColor(cv2.merge([cv2.LUT(h,pad(HL)),s,v]),cv2.COLOR_HSV2BGR)
    return cv2.LUT(im,TONE)
def ft(p,s): return ImageFont.truetype('../v4/fonts/'+p,int(s*U))
def label():
    im=Image.new('L',(OW,OH),0); d=ImageDraw.Draw(im); y=OH*.80; f1=ft('BebasNeue-Regular.ttf',150); f2=ft('Oswald%5Bwght%5D.ttf',44); X=OW*.055
    d.text((X,y),'CLINT',255,font=f1,anchor='ls'); d.rectangle([X+3*U,y+20*U,X+3*U+90*U,y+24*U],fill=255); d.text((X+2*U,y+82*U),'AWBS ENDURANCE',215,font=f2,anchor='ls')
    return np.asarray(im).astype(np.float32)/255
LAB=label(); rng=np.random.RandomState(3); NZ=rng.randn(4,4000)
def noise(k,t,f): x=t*f+500; i=int(x); u=x-i; u=u*u*(3-2*u); return NZ[k,i]*(1-u)+NZ[k,i+1]*u
def cam(s,g):
    cx,cy,W=camera(s,g); dx=dy=rot=0.; fl=0.
    ui=s['clip'] in('base','rank'); z=1+.10*min(1,max(0,(1578-W)/450 if ui else (1080-W)/120)); W=1920/z   # research: stay around 100-115%
    for (sh_,kb,num,big) in KILLS:
        k=(g-kb)*S
        if sh_ is s and k>=-.02:
            k=max(k,0); W*=1-(.055 if big else .035)*np.exp(-k/.11)
            a=(13 if big else 5)*np.exp(-k/.10); dx+=a*np.sin(k*2*np.pi*11)*.8; dy+=a*np.cos(k*2*np.pi*13); rot+=(.7 if big else .25)*np.exp(-k/.12)*np.sin(k*2*np.pi*8+.6)
            if big: fl=max(fl,.30*np.exp(-k/.05))
    if 0<=g<117 and s['clip'] not in('base','rank'): W*=1-.010*np.exp(-((g%4)*S)/.10)
    T=g*S+9; cx+=2.2*noise(0,T,.7); cy+=1.8*noise(1,T,.6)
    return cx,cy,W,dx,dy,rot,fl
WD=4.2                                        # whip length in output frames each side
def whip(g):                                  # sideways slide on three cuts only
    for s in SH:
        if s['tr']:
            q=(g-s['a'])*S*60
            if -WD<=q<WD: d=1 if s['tr']=='R' else -1; u=abs(q+.5)/WD; e=max(0,1-u)**2; return -d*np.sign(q+.5)*-e*OW*.55*(1 if q<0 else -1)*(-1 if q<0 else 1), 2*max(0,1-u)*OW*.55/WD
    return 0.,0.
def render(rd,fi):
    g,s=seg(fi); t=src(s,g); im,sc,x0,y0=frame(rd,s['clip'],t,BX[id(s)]); cx,cy,W,dx,dy,rot,fl=cam(s,g); H=W*OH/OW
    if s['clip'] in('base','rank') or 1: cx=min(max(cx,W/2+1),1919-W/2); cy=min(max(cy,H/2+1),887-H/2)
    z=OW/(W*sc); M=cv2.getRotationMatrix2D(((cx-x0)*sc,(cy-y0)*sc),rot,z); M[0,2]+=OW/2-(cx-x0)*sc+dx*U; M[1,2]+=OH/2-(cy-y0)*sc+dy*U
    o=cv2.warpAffine(im,M,(OW,OH),flags=cv2.INTER_CUBIC if z>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    w,bl=whip(g)
    if bl>1:
        o=cv2.warpAffine(o,np.float32([[1,0,w],[0,1,0]]),(OW,OH),borderMode=cv2.BORDER_REFLECT_101); o=cv2.blur(o,(int(bl)|1,1)); o=cv2.blur(o,(int(bl*.6)|1,1))
    ui=s['clip']=='rank'; o=grade(o,ui).astype(np.float32)
    if not ui: o*=VIG
    if fl>.01: o=o*(1+.55*fl)+70*fl
    b=1.
    if g>137: b=np.clip((END-.3-g)/3.7,0,1)
    return cv2.copyMakeBorder(np.clip(o*b,0,255).astype(np.uint8),BAR,BAR,0,0,cv2.BORDER_CONSTANT)
if __name__=='__main__':
    m=sys.argv[1]; rd=Src()
    if m=='full':
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; b=min(b,NFR)
        enc=['-c:v','libx264','-preset','veryfast','-crf','20'] if PV else ['-c:v','libx264','-preset','fast','-qp','8','-threads','1']
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{CH}','-r','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',*enc,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o+'.tmp.mp4'],stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(render(rd,f).tobytes())
        p.stdin.close(); assert p.wait()==0; os.replace(o+'.tmp.mp4',o)
    else:                                     # stills: out step step ...
        T=[]
        for q in sys.argv[3:]:
            f=round((float(q)+PRE)*S*60); r=cv2.resize(render(rd,f),(853,480),interpolation=cv2.INTER_AREA); cv2.putText(r,q,(8,470),0,.6,(0,255,255),2); T.append(r)
        while len(T)%3: T.append(np.zeros_like(T[0]))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(T[i:i+3]) for i in range(0,len(T),3)]),[1,90])
