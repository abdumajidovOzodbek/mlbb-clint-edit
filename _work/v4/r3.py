"""v3 renderer. r3.py v|h full F0 F1 OUT | stills OUT beats..."""
import os,sys,time; os.environ['OPENCV_OPENCL_RUNTIME']='disabled'
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from collections import OrderedDict
from plan import *
cv2.setNumThreads(int(os.environ.get('CVT','2')))
V=sys.argv[1]=='v'; W,H=(1440,2560) if V else (2560,1440); SW,SH=1920,888; BASE=W/458 if V else W/1440; U=W/1440 if V else W/2560*1.25
Y0,Y1=26,866                                      # keep the phone's status row and home bar out of frame
cl=lambda u:min(1.,max(0.,u))
# ---------- look ----------
def huelut(p): xs=[a for a,_ in p]; ys=[b for _,b in p]; return np.interp(np.arange(180.),xs,ys)
HS=huelut([(0,1.22),(18,1.20),(27,1.04),(38,.80),(70,.80),(84,.92),(100,1.08),(125,1.10),(150,1.18),(179,1.22)])
HV=huelut([(0,1.05),(20,1.05),(38,.86),(70,.82),(88,.90),(105,1.0),(150,1.05),(179,1.05)])
HH=huelut([(0,0),(30,0),(42,6),(70,10),(84,4),(95,0),(179,0)])
HB=huelut([(0,1.3),(14,1.3),(24,.25),(30,0),(140,0),(155,.9),(170,1.3),(179,1.3)])
g8=lambda a:np.pad(np.clip(a*128,0,255),(0,76)).round().astype('uint8'); GS,GV,GB=g8(HS),g8(HV),g8(HB); HL=np.pad(((np.arange(180)+HH)%180).round(),(0,76)).astype('uint8')
x=np.arange(256)/255.; cv=x+1.05*(x-.40)*x*(1-x); cv=np.clip((cv-.012)/.975,0,1); sh,hi=(1-x)**3*x*2.2,x**2
TONE=(np.dstack([np.clip(cv+.055*sh-.028*hi,0,1),np.clip(cv+.012*sh+.004*hi,0,1),np.clip(cv-.035*sh+.026*hi,0,1)])*255).round().astype('uint8')
def grade(im,brk):
    im=cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),1.6),-.35,0)
    lo=cv2.resize(cv2.GaussianBlur(cv2.resize(im,None,fx=.0625,fy=.0625,interpolation=cv2.INTER_AREA),(0,0),3),(im.shape[1],im.shape[0])); im=cv2.addWeighted(im,1.14,lo,-.14,0)
    im=cv2.subtract(im,cv2.convertScaleAbs(cv2.subtract(lo,(150,150,150,0)),alpha=.45))                      # hold big explosions back so they keep detail
    h,s,v=cv2.split(cv2.cvtColor(im,cv2.COLOR_BGR2HSV)); s=cv2.multiply(s,cv2.LUT(h,GB if brk else GS),scale=1/128)
    if not brk: v=cv2.multiply(v,cv2.LUT(h,GV),scale=1/128)
    im=cv2.LUT(cv2.cvtColor(cv2.merge([cv2.LUT(h,HL),s,v]),cv2.COLOR_HSV2BGR),TONE)
    q=cv2.resize(im,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA); m=cv2.convertScaleAbs(cv2.subtract(cv2.max(cv2.max(q[...,0],q[...,1]),q[...,2]),190),alpha=3.2)
    q=cv2.multiply(q,cv2.merge([m]*3),scale=1/255); gl=cv2.addWeighted(cv2.GaussianBlur(q,(0,0),3),.20,cv2.GaussianBlur(q,(0,0),15),.24,0)
    return cv2.add(im,cv2.resize(gl,(im.shape[1],im.shape[0])))
from clean2 import SHP
_m=cv2.resize((np.any([v for k,v in SHP.items() if k not in('joy','chat')],0)*255).astype(np.uint8),None,fx=2,fy=2); BD=cv2.GaussianBlur(cv2.subtract(cv2.dilate(_m,np.ones((17,17),np.uint8)),cv2.erode(_m,np.ones((17,17),np.uint8))),(0,0),5)
def soften(im):                                                       # melt hard seams left where a button covered something moving
    q=cv2.resize(cv2.GaussianBlur(cv2.resize(im,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),4),(im.shape[1],im.shape[0]))
    d=cv2.absdiff(im,q); d=cv2.max(cv2.max(d[...,0],d[...,1]),d[...,2]); w=cv2.blur(cv2.multiply(cv2.convertScaleAbs(cv2.subtract(d,14),alpha=8),BD,scale=1/255),(15,15)); w=cv2.merge([w]*3)
    return cv2.add(cv2.multiply(im,cv2.bitwise_not(w),scale=1/255),cv2.multiply(q,w,scale=1/255))
class Src:
    c=OrderedDict(); fl=None
    def fr(s,n,i,brk):
        k=(n,i,brk)
        if k not in s.c:
            p=f'up2/{n}_{i:04d}.jpg'; im=cv2.imread(p) if os.path.exists(p) else None
            if im is None and not os.path.exists(f'cl3/{n}_{i:04d}.png'):
                assert sys.argv[2]!='full',(n,i); c=cv2.VideoCapture(f'/home/user/mlbb-clint-edit/_work/clips/{n}.mp4'); c.set(1,i); im=cv2.resize(c.read()[1],None,fx=2,fy=2)
            if im is None: im=cv2.resize(cv2.imread(f'cl3/{n}_{i:04d}.png'),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
            if n not in('rank','base'): im=soften(im)
            s.c[k]=grade(im,brk)
            while len(s.c)>3: s.c.popitem(False)
        return s.c[k]
    def get(s,seg,u,brk):
        i,a=src(seg,u); n=seg['clip']; A=s.fr(n,i,brk)
        if not a: return A
        Bf=s.fr(n,i+1,brk); k=(n,i,brk)
        if s.fl is None or s.fl[0]!=k:
            g=[cv2.resize(cv2.cvtColor(q,cv2.COLOR_BGR2GRAY),(960,444),interpolation=cv2.INTER_AREA) for q in(A,Bf)]
            F=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(g[0],g[1],None); s.fl=(k,cv2.resize(cv2.GaussianBlur(F,(0,0),2.5),(SW,SH))*4)
        F=cv2.resize(s.fl[1],(2*SW,2*SH)); h,w=A.shape[:2]; F=F[:h,:w]
        return cv2.addWeighted(cv2.remap(A,GX-a*F,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),1-a,cv2.remap(Bf,GX+(1-a)*F,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),a,0)
GX=np.dstack(np.meshgrid(np.arange(2*SW,dtype=np.float32),np.arange(2*SH,dtype=np.float32))); rd=Src()
# ---------- camera ----------
def io(u): u=cl(u); return 4*u**3 if u<.5 else 1-(-2*u+2)**3/2
def sine(u): return .5-.5*np.cos(np.pi*cl(u))
def out5(u): return 1-(1-cl(u))**5
rng=np.random.default_rng(7); NO=[PchipInterpolator(np.arange(400),rng.uniform(-1,1,400)*np.tile([1,-1],200)*.5+rng.uniform(-.5,.5,400)) for _ in range(6)]
def noise(c,t,f): return float(NO[c]((t*f)%398))
TI,TO=.26,.13
def cam(s,u):
    kb=s['kb']; n=s['n']; T=(s['start']+u)*B; sg=s['sg']; pl='z' in s; big=s['big']; k=(u-kb)*B if kb is not None else -9
    p0,p1,p2=(np.array(s[q],float) for q in('p0','p1','p2'))
    if pl:
        P=p0.copy(); z=s['z']+(s['z2']-s['z'])*(out5(u/n) if s.get('kb')==0 and s['clip']=='base' else sine(u/n)); rot=sg*1.0*(2*u/n-1) if s['clip']!='rank' else 0; yaw=sg*4*(2*u/n-1); pit=0
        if not V and 'hz' in s: z*=s['hz']; P=np.array(s['hp'],float)
    elif s.get('hook'): P=p0+(p2-p0)*sine(u/n); z=1.22-.06*sine(u/n); rot=2; yaw=-5; pit=0
    else:
        w=.55; a=io((u-(kb-w+.04))/w); b=sine((u-kb-.5)/(n-kb-.5)); P=p0+(p1-p0)*a+(p2-p1)*b
        pre=sine(u/kb); z=1.09+.07*pre+.10*a-.13*b; rot=sg*(-2.4*(1-a)*pre+2.0*a*(1-1.6*b)); yaw=sg*(8*pre*(1-a)-6*a+9*b); pit=sg*3*(pre-a)
        if s.get('brk') and k<0: z=1.09+.36*sine(u/kb); rot=-4*sine(u/kb); yaw=10*sine(u/kb)
    if not V and not pl: P=np.array([975+(P[0]-960)*(.72 if P[0]>960 else .25),430+(P[1]-430)*.7]); z*=1.05; yaw*=.7
    if (s['start']+u<12 or s['start']+u>=16) and s['clip']!='rank': q=((s['start']+u)%1)*B; z+=(.030 if s['start']+u>=16 else .018)*np.exp(-q/.12)*(1-np.exp(-q/.015))
    dx=dy=0.
    if k>=0 and s['clip']!='rank':                       # impact: 3 hard frames, then a quick settle
        A=1.0 if big else .66; e=.82*np.exp(-k/.075)+.18*np.exp(-k/.26); r=min(1,k/.012); d=np.array([sg*.75,-.66]); osc=np.cos(k*2*np.pi*13)
        dx=A*U*e*r*(66*d[0]*osc+34*noise(0,T,19)); dy=A*U*e*r*(66*d[1]*osc+34*noise(1,T,18)); rot+=A*4.0*e*noise(2,T,13)*r; yaw+=A*5*e*noise(3,T,11)*r; pit+=A*5*e*noise(4,T,11)*r
        z+=A*(.42*np.exp(-k/.075)-.06*np.exp(-k/.2)*np.sin(k*15))
    if s['clip']!='rank': dx+=4*U*noise(0,T,1.2); dy+=5*U*noise(1,T,1.0); rot+=.35*noise(2,T,.8)
    if s.get('brk') and -.7<k<0: q=(k+.7)/.7; dx+=9*U*q*noise(3,T,16); dy+=9*U*q*noise(4,T,16)
    if s['clip']=='rank': z*=.916
    fit=V and 48<=s['start']<50                                        # whole VICTORY sign in the narrow frame
    if fit: z=.875-.05*sine((s['start']+u-48)/2)
    t=u*B; r=(n-u)*B; TX=430 if V else 330
    for tr,q,io_ in((s['tr'],(1-cl(t/TI))**4 if t<TI else 0,1),(s['next'],(1-r/TO)**3 if r<TO else 0,-1)):   # transitions travel over real picture, never past its edge
        if not tr or not q or s['clip']=='rank' and tr!='zoom': continue
        if tr in'LR': P[0]+=io_*(1 if tr=='L' else -1)*TX*q*-1; z*=1+(.16 if V else .42)*q
        elif tr=='zoom': z*=1+(1.0 if io_==1 else .9)*q
        else: rot+=io_*(30 if V else 24)*q; z*=1+.85*q
    zz=max(z,1.06 if V else 1.12) if s['clip']!='rank' and not fit else z; mx,my=W/BASE/zz/2+6,H/BASE/zz/2+2
    y0,y1=(Y0,Y1) if s['clip']!='rank' else (0,SH-34)
    P=np.array([min(max(P[0],mx),SW-mx) if 2*mx<SW else SW/2,min(max(P[1],y0+my),y1-my) if 2*my<y1-y0 else (y0+y1)/2])
    if fit: P=np.array([960.,824-my])
    return P[0],P[1],zz,rot,yaw,pit,dx,dy
def homo(c):
    cx,cy,z,ro,ya,pi,dx,dy=c; sc=BASE*z; r,y,p=np.radians([ro,ya,pi]); f=1.6*max(W,H)
    Rz=np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1]]); Ry=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]); Rx=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]])
    R=Rx@Ry@Rz; M=np.column_stack([R[:,0],R[:,1],[0,0,f]])
    return np.array([[f,0,W/2+dx],[0,f,H/2+dy],[0,0,1]])@M@np.array([[sc/2,0,-cx*sc],[0,sc/2,-cy*sc],[0,0,1]])   # source is 2x
PT=np.float64([[W*.1,H*.1,1],[W*.9,H*.1,1],[W*.1,H*.9,1],[W*.9,H*.9,1],[W/2,H/2,1]]).T
def shoot(im,s,u):
    kbh=s['kb'] is not None and 0<=(u-s['kb'])*B<.4
    sh=(.55 if kbh else .85)/FPS/B; ua=max(0,u-sh/2); ub=min(s['n']-1e-4,u+sh/2); kb=s['kb']
    if kb is not None and u>=kb-1e-6: ua=max(ua,min(kb+1e-6,ub-1e-6))
    elif kb is not None: ub=min(ub,max(kb-1e-6,ua+1e-6))
    H0,H1=homo(cam(s,ua)),homo(cam(s,ub)); q=H1@(np.linalg.inv(H0)@PT); q=q[:2]/q[2]; d=float(np.abs(q-PT[:2]).max())/U
    if d<7: return cv2.warpPerspective(im,homo(cam(s,u)),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101),d
    lo=1 if d<36 else 2 if d<150 else 4; N=min(int(np.ceil(d/(4 if lo==1 else 6))),140); w,h=W//lo,H//lo; D=np.diag([1/lo,1/lo,1]); acc=np.zeros((h,w,3),np.float32)
    for j in range(N): cv2.accumulate(cv2.warpPerspective(im,D@homo(cam(s,ua+(ub-ua)*(j+.5)/N)),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101),acc)
    acc=cv2.convertScaleAbs(acc,alpha=1/N); return (cv2.resize(acc,(W,H),interpolation=cv2.INTER_CUBIC) if lo>1 else acc),d
# ---------- titles ----------
FT='fonts/Anton-Regular.ttf'; F2='fonts/BarlowCondensed-BlackItalic.ttf'; TC={}
def title(t,size,tr=0,font=FT,skew=.17,fire=True):
    k=(t,size,tr,font,fire)
    if k in TC: return TC[k]
    f=ImageFont.truetype(font,size); xs=[0]
    for c in t: xs.append(xs[-1]+f.getlength(c)+tr)
    pad=int(size*.55); w=int(xs[-1]-tr)+2*pad; h=int(size*1.35)+2*pad; m=Image.new('L',(w,h),0); d=ImageDraw.Draw(m)
    for c,x0 in zip(t,xs): d.text((pad+x0,pad),c,255,font=f)
    m=np.array(m); 
    if skew: m=cv2.warpAffine(m,np.float32([[1,-skew,skew*h/2],[0,1,0]]),(w,h),flags=cv2.INTER_CUBIC)
    ys=np.flatnonzero(m.max(1)>20); g=np.clip((np.arange(h)-ys[0])/(ys[-1]-ys[0]),0,1)[:,None,None]
    top,bot=np.array([255,255,255.]),np.array([150,205,255.]) if fire else np.array([255,255,255.]); col=top*(1-g**1.6)+bot*g**1.6; col=np.repeat(col,w,1)
    a=m[...,None]/255.; sd=cv2.GaussianBlur(m,(0,0),size*.10)[...,None]/255.*.75; gl=cv2.GaussianBlur(m,(0,0),size*.05)[...,None]/255.
    A=a+(1-a)*sd; rgb=(col*a)/np.maximum(A,1e-4); TC[k]=(np.dstack([rgb,A*255]).clip(0,255).astype('uint8'),w-2*pad,ys[0],ys[-1]); return TC[k]
def put(img,T,cx,cy,sc,al,blur=0,split=0):
    im,iw,ya,yb=T
    if al<=.01: return
    sc*=min(1,W*(.84 if V else .7)/iw); im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR)
    if blur>1: im=cv2.blur(im,(int(blur),1))
    h,w=im.shape[:2]; X=int(cx-w/2); Y=int(cy-(ya+yb)/2*sc)
    def blit(dx,ch,al):
        x=X+int(dx); x0,y0,x1,y1=max(x,0),max(Y,0),min(x+w,W),min(Y+h,H)
        if x1<=x0 or y1<=y0: return
        p=im[y0-Y:y1-Y,x0-x:x1-x]; a=p[...,3:].astype(np.float32)*(al/255); r=img[y0:y1,x0:x1]; c=p[...,:3].astype(np.float32)
        v=r*(1-a)+c*a
        for q in ch: r[...,q]=v[...,q].astype('uint8')
    if split>1: blit(-split,(0,),al); blit(0,(1,),al); blit(split,(2,),al)
    else: blit(0,(0,1,2),al)
yy,xx=np.arange(H,dtype=np.float32)[:,None]/H,np.arange(W,dtype=np.float32)[None]/W
vg=1-.44*np.clip((xx-.5)**2*1.35+(yy-.47)**2*1.35,0,1)**1.2; vg=vg*(1-(.34 if V else .14)*np.clip((yy-(.70 if V else .78))/.3,0,1)**1.3); VG=np.dstack([(np.clip(vg,0,1)*255).astype('uint8')]*3)
r=np.sqrt(((xx-.5)/(.62 if V else .60))**2+((yy-.47)/(.46 if V else .62))**2); DM=np.clip((r-.80)/.45,0,1)**1.3; DM3=np.dstack([(DM*255).astype('uint8')]*3); del vg,r,DM
def lens(o):                                                          # shallow focus: edges fall out of focus, the fight stays sharp
    q=cv2.resize(cv2.GaussianBlur(cv2.resize(o,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),3.2),(W,H)); return cv2.add(cv2.multiply(o,cv2.bitwise_not(DM3),scale=1/255),cv2.multiply(q,DM3,scale=1/255))
def rays(o,g):
    s=cv2.subtract(cv2.resize(o,(W//8,H//8),interpolation=cv2.INTER_AREA),(135,135,135,0)); w,h=s.shape[1],s.shape[0]
    for st in(.05,.10,.20): s=cv2.addWeighted(s,.62,cv2.warpAffine(s,np.float32([[1+st,0,-w/2*st],[0,1+st,-h/2*st]]),(w,h)),.62,0)
    return cv2.add(o,cv2.resize(cv2.convertScaleAbs(s,alpha=g),(W,H)))
def frame(fi):
    b,s,u=seg(fi); kb=s['kb']; k=(u-kb)*B if kb is not None else -9; brk=bool(s.get('brk') and k<-1e-6); big=s['big']; rank=s['clip']=='rank'
    o,d=shoot(rd.get(s,u,brk),s,u)
    if not rank: o=lens(o)
    e=float(np.exp(-k/.07)) if k>=0 else 0.
    if e>.05:
        o=rays(o,(.24 if big else .14)*e); c=(.014 if big else .009)*e; ch=list(cv2.split(o))
        for j,q in((2,1+c),(0,1-c)): ch[j]=cv2.warpAffine(ch[j],np.float32([[q,0,W/2*(1-q)],[0,q,H/2*(1-q)]]),(W,H),borderMode=cv2.BORDER_REFLECT_101)
        o=cv2.merge(ch)
    o=cv2.multiply(o,VG,scale=1/255)
    if brk: o=cv2.convertScaleAbs(o,alpha=.80+.14*sine(u/kb))
    if big and 0<=k<2/FPS-1e-6 and s['clip']!='base' and not s.get('hook'):
        g=cv2.convertScaleAbs(cv2.subtract(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),62),alpha=1.4); o=cv2.merge([cv2.convertScaleAbs(g,alpha=.92),g,g])
    ty=H*(.70 if V else .80); rem=(s['n']-u)*B
    def slam(t,size,cx,cy,k,al=1,trk=0,font=FT,fire=True):
        q=np.exp(-k/.035); put(o,title(t,int(size),trk,font,fire=fire),cx,cy,1+.9*q+.03*k,al*cl(k/.03),0,int(26*U*np.exp(-k/.05)))
    if k>=0 and s['num']:
        al=cl((rem-.02)/.08); c=cam(s,u); jx,jy=(c[6]*.3,c[7]*.3) if rem>.1 else (0,0); word=s['text'] if V or s['num']==1 else None              # 16:9 shows the game's own banner, so no second title there
        if word: slam(word,(205 if len(word)<10 else 185)*U*(1 if V else .74),W/2+jx,ty+jy,k,al)
        lab=f"{s['num']:02d} / 14"
        if word: 
            if k>.05: put(o,title(lab,int((78 if V else 60)*U),int(6*U),F2,0,False),W/2+jx,ty+jy+(158 if V else 120)*U,1,al*cl((k-.05)/.08))
        else: slam(lab,(150 if V else 115)*U,W/2+jx,ty+jy+((235 if V else 60)*U if s['num'] in(9,10,11,14) else 0),k,al,int(6*U),F2,False)
    elif k>=0 and s['text'] and (V or s['clip']!='legend'):
        tx,yy_=(s['tpv'] if V else s['tph']) if 'tpv' in s else (.5,ty/H); slam(s['text'],(190 if V else 150)*U,W*tx,H*yy_,k,1 if rank else cl((rem-.02)/.08))
    if s.get('hook') or (b<1.75):
        al=cl((1.75-b)*B/.10); slam('14 KILLS',(330 if V else 215)*U,W/2,H*(.68 if V else .74),b*B+.055,al)
        put(o,title('MYTHICAL GLORY CLINT',int((88 if V else 66)*U),int(14*U),F2,0,False),W/2,H*(.68 if V else .74)+(230 if V else 158)*U,1,al*cl((b*B-.10)/.1))
    return o
if __name__=='__main__':
    m=sys.argv[2]
    if m=='stills':
        t0=time.time(); t=[]; f=.1875 if V else .225; q=[float(v) for v in sys.argv[4:]]
        for bt in q: im=cv2.resize(frame(round(bt*B*FPS)),None,fx=f,fy=f,interpolation=cv2.INTER_AREA); cv2.putText(im,f'{bt:.2f}',(4,18),0,.55,(0,255,255),1,cv2.LINE_AA); t.append(im)
        print(f'{(time.time()-t0)/len(q)*1000:.0f} ms/frame'); c=7 if V else 3
        while len(t)%c: t.append(np.zeros_like(t[0]))
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(t[i:i+c]) for i in range(0,len(t),c)]),[1,92])
    elif m=='one': cv2.imwrite(sys.argv[3],frame(round(float(sys.argv[4])*B*FPS)),[1,92])
    else:
        with open(sys.argv[5],'wb') as F:
            for i in range(int(sys.argv[3]),int(sys.argv[4])): F.write(cv2.imencode('.jpg',frame(i),[1,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])[1])
