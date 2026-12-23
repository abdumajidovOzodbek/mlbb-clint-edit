"""v2: tracked camera, true motion blur, flow slow-mo, film grade. edit2.py v|h full F0 F1 OUT | stills OUT beats.. | strip OUT beat nframes step"""
import os; os.environ['OPENCV_OPENCL_RUNTIME']='disabled'
import cv2, sys, subprocess, time, numpy as np
from scipy.interpolate import PchipInterpolator
cv2.setNumThreads(int(os.environ.get('CVT','4')))
FPS=60; B=2/3; V=sys.argv[1]=='v'; W,H=(1440,2560) if V else (2560,1440)
SW,SH=1920,888; BASE=W/500 if V else W/1579; U=W/1440 if V else W/2560*1.25
OFF=dict(first=356.5,triple1=381,unstop=536,triple2=679,mega=707,k10=794,monster=834,godlike=848,legend=864,legend2=889,base=901.5,rank=911)
def hit(clip,start,n,kb,K,pre,p0,p1,p2,tr,text=None,num=None,big=False,**k):
    keys=[(0,K-pre),(kb-.38,K-.11),(kb,K-.02),(kb+.22,K+.20),(kb+.72,K+.36),(n,K+.36+(n-kb-.72)*B*1.1)]
    return dict(clip=clip,start=start,n=n,kb=kb,keys=keys,p0=p0,p1=p1,p2=p2,tr=tr,text=text,num=num,big=big,**k)
def plain(clip,start,n,a,b,p,tr,z=1.12,z2=None,**k):
    return dict(clip=clip,start=start,n=n,kb=k.pop('kb',None),keys=k.pop('keys',[(0,a),(n,b)]),p0=p,p1=p,p2=p,tr=tr,z=z,z2=z2 or z+.1,text=k.pop('text',None),num=None,big=k.pop('big',False),**k)
C=(985,420)
S=[
 hit('first',0,3,2,360.18,1.1,C,(1390,480),(1290,440),None,'FIRST KILL',1),
 hit('triple1',3,2,1,384.18,.7,(1020,400),(1215,350),(1180,370),'L',None,2),
 hit('triple1',5,2,1,387.75,.7,(1080,420),(1420,400),(1380,400),'R','DOUBLE KILL',3),
 hit('triple1',7,3,1,390.58,.8,(1080,400),(1420,350),(1200,390),'zoom','TRIPLE KILL',4,True),
 hit('unstop',10,2,1,540.58,.7,(1040,410),(1370,360),(1330,370),'U','UNSTOPPABLE',5),
 dict(clip='triple2',start=12,n=6,kb=4,keys=[(0,679.7),(1.2,680.30),(3.55,681.06),(4,681.20),(4.24,681.43),(4.85,681.64),(6,682.45)],p0=(985,430),p1=(1430,340),p2=(1200,390),tr='D',text=None,num=6,big=True,brk=True),
 hit('triple2',18,3,2,689.25,1.25,(960,430),(740,350),(860,400),'spin','DOUBLE KILL',7),
 hit('triple2',21,3,1,692.43,.8,(930,420),(530,350) if V else (620,350),(640,380) if V else (950,420),'L','TRIPLE KILL',8,True),
 hit('mega',24,4,2,712.22,1.7,(1130,430),(900,400),(950,410),'zoom','MEGA KILL',9),
 hit('k10',28,2,1,798.70,.8,(960,440),(960,360),(960,390),'U','UNSTOPPABLE',10),
 hit('monster',30,3,2,839.15,.95,(950,430),(950,350),(960,400),'R','MONSTER KILL',11),
 hit('godlike',33,4,3,853.50,2.0,(1040,420),(1450,340),(1380,360),'spin','GODLIKE',12,True),
 hit('legend',37,4,3,873.85,1.9,(1020,410),(1450,350) if V else (1420,350),(1440,365) if V else (1330,370),'L','LEGENDARY',13,True),
 plain('legend',41,1,875.95,876.75,(930,410),'zoom',text='WIPED OUT',kb=0),
 hit('legend2',42,3,2,892.05,1.1,(945,440),(905,350),(935,390),'D','LEGENDARY',14,True),
 plain('base',45,1,906.2,907.76,(930,400),'zoom',1.05,1.35),
 plain('base',46,2.35,0,0,(930,420),None,1.25,1.0,kb=0,big=True,keys=[(0,907.77),(1.0,908.00),(2.35,908.75)]),
 plain('base',48.35,.35,910.55,910.82,(960,430),None,.96,.94),
 plain('rank',48.7,1.6,911.0,911.45,(960,430),None,.94,.90),
 plain('rank',50.3,1.9,912.6,913.6,(960,430),'U',.98,1.06),
 plain('rank',52.2,2.3,917.16,917.72,(343,400),'zoom',1.12,1.0,text='14 / 2 / 5',kb=.1,hz=1.4,hp=(620,325),tp=(.5,.835) if V else (.74,.56)),
]
TOTAL=54.5
for i,s in enumerate(S): s['f']=PchipInterpolator(*zip(*s['keys'])); s['d']=s['f'].derivative(); s['sg']=1 if i%2 else -1; s['i']=i; s['next']=S[i+1]['tr'] if i+1<len(S) else None
# ---------- colour: hue-aware grade done once per source frame ----------
def huelut(pts):
    h=np.arange(180.); p=sorted(pts); xs=[a for a,_ in p]; ys=[b for _,b in p]
    return np.interp(h,xs+[180+xs[0]],ys+[ys[0]]) if xs[0]==0 else np.interp(h,xs,ys)
HS=huelut([(0,1.28),(18,1.25),(27,1.0),(38,.76),(70,.74),(84,.85),(100,1.12),(125,1.15),(150,1.22),(170,1.28)])
HV=huelut([(0,1.06),(20,1.05),(38,.90),(70,.86),(88,.95),(105,1.04),(150,1.06)])
HH=huelut([(0,0),(30,0),(42,7),(70,10),(84,4),(95,0),(170,0)])
HSB=huelut([(0,1.35),(14,1.3),(24,.25),(30,0),(140,0),(155,.9),(170,1.35)])     # break: only fire keeps its colour
HL=((np.arange(180)+HH)%180).round().astype('uint8'); HL=np.pad(HL,(0,76)).astype('uint8')
g8=lambda a:np.pad(np.clip(a*128,0,255),(0,76)).round().astype('uint8')
GS,GV,GB=g8(HS),g8(HV),g8(HSB)
x=np.arange(256)/255.; cv=np.clip(x+.55*(x-.42)*x*(1-x)*2.2,0,1); cv=np.clip((cv-.018)/.965,0,1)
sh,hi=(1-x)**3*x*2.2,x**2
TONE=np.dstack([np.clip(cv+.085*sh-.035*hi,0,1),np.clip(cv+.022*sh+.004*hi,0,1),np.clip(cv-.05*sh+.03*hi,0,1)])*255; TONE=TONE.round().astype('uint8')
def clean(im):                                                                   # smooth blocky phone chroma, soften codec noise, keep edges
    y,cr,cb=cv2.split(cv2.cvtColor(im,cv2.COLOR_BGR2YCrCb)); y=cv2.addWeighted(y,.35,cv2.bilateralFilter(y,5,16,2.2),.65,0)
    sm=lambda c:cv2.GaussianBlur(cv2.medianBlur(c,5),(0,0),1.5)
    return cv2.cvtColor(cv2.merge([y,sm(cr),sm(cb)]),cv2.COLOR_YCrCb2BGR)
def grade(im,brk):
    im=clean(im)
    im=cv2.addWeighted(im,1.6,cv2.GaussianBlur(im,(0,0),1.3),-.6,0)                               # detail
    lo=cv2.resize(cv2.GaussianBlur(cv2.resize(im,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),3),(SW,SH)); im=cv2.addWeighted(im,1.28,lo,-.28,0); im=cv2.subtract(im,cv2.convertScaleAbs(cv2.subtract(lo,(135,135,135,0)),alpha=.5))  # clarity
    h,s,v=cv2.split(cv2.cvtColor(im,cv2.COLOR_BGR2HSV))
    s=cv2.multiply(s,cv2.LUT(h,GB if brk else GS),scale=1/128); 
    if not brk: v=cv2.multiply(v,cv2.LUT(h,GV),scale=1/128)
    im=cv2.LUT(cv2.cvtColor(cv2.merge([cv2.LUT(h,HL),s,v]),cv2.COLOR_HSV2BGR),TONE)
    q=cv2.resize(im,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); m=cv2.max(cv2.max(q[...,0],q[...,1]),q[...,2]); m=cv2.convertScaleAbs(cv2.subtract(m,195),alpha=3.2)
    q=cv2.multiply(q,cv2.merge([m]*3),scale=1/255); gl=cv2.addWeighted(cv2.GaussianBlur(q,(0,0),4),.34,cv2.GaussianBlur(q,(0,0),16),.34,0)
    return cv2.add(im,cv2.resize(gl,(SW,SH)))
class Rd:
    def __init__(s): s.key=None
    def open(s,seg,i):
        s.key=seg['i']; s.brk=False; s.c=cv2.VideoCapture(f"clips/{seg['clip']}.mp4",cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
        j=max(0,i-1); s.c.set(1,j) if j else None; s.i=int(s.c.get(1))-1; s.buf={}; s.fl=None
    def fr(s,i,brk):
        if (i,brk) in s.buf: return s.buf[i,brk]
        while s.i<i:
            if not s.c.grab(): return s.last
            s.i+=1; s.raw=None
        if s.raw is None: ok,f=s.c.retrieve(); s.raw=f if ok else s.raw
        s.last=grade(s.raw,brk); s.buf={k:v for k,v in s.buf.items() if k[0]>=i-1 and k[1]==brk}; s.buf[i,brk]=s.last; return s.last
    def get(s,seg,t,speed,brk):
        p=(t-OFF[seg['clip']])*FPS; i=int(p+1e-6); a=p-i
        if s.key!=seg['i'] or s.i>i+1: s.open(seg,i)
        if speed>.85 or a<.12: return s.fr(i,brk) if a<.5 or s.i>i else s.fr(i+1,brk)
        A=s.fr(i,brk); Bf=s.fr(i+1,brk)
        if a>.88: return Bf
        if s.fl is None or s.fl[0]!=(i,brk):                                       # optical-flow in-between frames
            g=[cv2.resize(cv2.cvtColor(q,cv2.COLOR_BGR2GRAY),(480,222),interpolation=cv2.INTER_AREA) for q in(A,Bf)]
            d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); F=cv2.GaussianBlur(d.calc(g[0],g[1],None),(0,0),2)
            s.fl=((i,brk),cv2.resize(F,(SW,SH))*4)
        F=s.fl[1]; m1=GX-a*F; m2=GX+(1-a)*F
        return cv2.addWeighted(cv2.remap(A,m1,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),1-a,cv2.remap(Bf,m2,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),a,0)
GX=np.dstack(np.meshgrid(np.arange(SW,dtype=np.float32),np.arange(SH,dtype=np.float32))); rd=Rd()
# ---------- camera ----------
cl=lambda u:min(1.,max(0.,u))
def io(u): u=cl(u); return 4*u**3 if u<.5 else 1-(-2*u+2)**3/2
def sine(u): return .5-.5*np.cos(np.pi*cl(u))
def out5(u): return 1-(1-cl(u))**5
rng=np.random.default_rng(7); NO=[PchipInterpolator(np.arange(400),rng.uniform(-1,1,400)*np.tile([1,-1],200)*.5+rng.uniform(-.5,.5,400)) for _ in range(6)]
def noise(c,t,f): return float(NO[c]((t*f)%398))
DIR=dict(L=(1,0),R=(-1,0),U=(0,1),D=(0,-1))
def cam(s,u):
    kb=s['kb']; n=s['n']; T=(s['start']+u)*B; sg=s['sg']; plain='z' in s; big=s['big']; k=(u-kb)*B if kb is not None else -9
    p0,p1,p2=(np.array(s[q],float) for q in('p0','p1','p2'))
    if plain:
        P=p0; z=s['z']+(s['z2']-s['z'])*(out5(u/n) if s.get('kb')==0 and s['clip']=='base' else sine(u/n)); rot=sg*1.2*(2*u/n-1); yaw=sg*5*(2*u/n-1); pit=0
        if not V and 'hz' in s: z*=s['hz']; P=np.array(s['hp'],float)
    else:
        w=.62; a=io((u-(kb-w+.06))/w); b=sine((u-kb-.45)/(n-kb-.45)); P=p0+(p1-p0)*a+(p2-p1)*b
        pre=sine(u/kb); z=1.07+.08*pre+.08*a-.11*b
        rot=sg*(-2.6*(1-a)*pre+2.2*a*(1-1.6*b)); yaw=sg*(9*pre*(1-a)-7*a+11*b); pit=sg*3*(pre-a)
        if s.get('brk') and k<0: z=1.08+.34*sine(u/kb); rot=-5*sine(u/kb); yaw=12*sine(u/kb)
    if 16<=s['start']+u<46: z+=.028*np.exp(-((u%1)*B)/.14)*(1-np.exp(-((u%1)*B)/.018))
    dx=dy=0.
    if k>=0:                                                                   # impact: recoil spring + smooth decaying shake
        A=1.0 if big else .62; e=np.exp(-k/.21); r=min(1,k/.02)
        dx=A*62*U*e*noise(0,T,15)*r; dy=A*78*U*e*noise(1,T,14)*r; rot+=A*4.2*e*noise(2,T,11)*r; yaw+=A*7*e*noise(3,T,9)*r; pit+=A*6*e*noise(4,T,9)*r
        z+=A*(.34*np.exp(-k/.10)-.07*np.exp(-k/.22)*np.sin(k*16))
    dx+=5*U*noise(0,T,1.3); dy+=6*U*noise(1,T,1.1); rot+=.45*noise(2,T,.9)      # handheld drift
    if s.get('brk') and -.7<k<0: q=(k+.7)/.7; dx+=11*U*q*noise(3,T,16); dy+=11*U*q*noise(4,T,16)
    t=u*B; r=(n-u)*B; tr=s['tr']                                               # whip / spin / push transitions
    if tr and t<.30:
        q=(1-cl(t/.30))**4
        if tr in DIR: dx+=DIR[tr][0]*W*(1.05 if V else .62)*q; dy+=DIR[tr][1]*H*.75*q; z+=.10*q
        elif tr=='zoom': z*=1-.42*q
        else: rot+=48*q; z*=1+.5*q
    tr=s['next']
    if tr and r<.12:
        q=(1-r/.12)**3
        if tr in DIR: dx-=DIR[tr][0]*W*.55*q; dy-=DIR[tr][1]*H*.35*q
        elif tr=='zoom': z*=1+.75*q
        else: rot-=26*q; z*=1+.3*q
    if not V and not plain: P=np.array([960+(P[0]-960)*.5,430+(P[1]-430)*.6]); z*=1.07; yaw*=.7
    zz=max(z,.5); mx,my=W/BASE/zz/2+8,H/BASE/zz/2+6
    P=np.array([min(max(P[0],mx),SW-mx) if 2*mx<SW else SW/2, min(max(P[1],my),864-my) if 2*my<864 else 864-my])   # 864: stay above the phone's home bar
    return P[0],P[1],zz,rot,yaw,pit,dx,dy
def homo(c,ex=1.):
    cx,cy,z,ro,ya,pi,dx,dy=c; sc=BASE*z*ex; r,y,p=np.radians([ro,ya,pi]); f=1.6*max(W,H)
    Rz=np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1]]); Ry=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]); Rx=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]])
    R=Rx@Ry@Rz; M=np.column_stack([R[:,0],R[:,1],[0,0,f]])
    return np.array([[f,0,W/2+dx],[0,f,H/2+dy],[0,0,1]])@M@np.array([[sc,0,-cx*sc],[0,sc,-cy*sc],[0,0,1]])
PT=np.float64([[W*.1,H*.1,1],[W*.9,H*.1,1],[W*.1,H*.9,1],[W*.9,H*.9,1],[W/2,H/2,1]]).T
def shoot(src,s,u):
    sh=.85/FPS/B; ua=max(0,u-sh/2); ub=min(s['n']-1e-4,u+sh/2); kb=s['kb']
    if kb is not None and u>=kb-1e-6: ua=max(ua,min(kb+1e-6,ub-1e-6))      # never blur across the hit itself (double image)
    elif kb is not None: ub=min(ub,max(kb-1e-6,ua+1e-6))
    H0,H1=homo(cam(s,ua)),homo(cam(s,ub))
    q=np.linalg.inv(H0)@PT; q=H1@q; q=q[:2]/q[2]; d=float(np.abs(q-PT[:2]).max())
    N=int(np.clip(np.ceil(d/((13 if d<160*U else 20)*U)),1,44)); n0=N; acc=None
    if N==1: return cv2.warpPerspective(src,homo(cam(s,u)),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101),1
    lo=1 if N<4 else 2 if N<12 else 4; w,h=W//lo,H//lo; D=np.diag([1/lo,1/lo,1]); N=min(int(np.ceil(d/((5 if lo==1 else 6)*U))),160)      # heavy blur needs no full-res samples
    for j in range(N):
        f=cv2.warpPerspective(src,D@homo(cam(s,ua+(ub-ua)*(j+.5)/N)),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
        acc=np.zeros((h,w,3),np.float32) if acc is None else acc; cv2.accumulate(f,acc)
    acc=cv2.convertScaleAbs(acc,alpha=1/N)
    return (cv2.resize(acc,(W,H),interpolation=cv2.INTER_CUBIC) if lo>1 else acc),n0
# ---------- text ----------
def label(t,size,track,wt):                      # text is pre-drawn (text/*.png) because the font is Windows-only
    im=cv2.imread(f"text/{t.replace(' ','_').replace('/','-')}_{size}.png",cv2.IMREAD_UNCHANGED); assert im is not None,(t,size)
    return im,im.shape[1]-2*int(size*.6)
L={}
def put(img,t,size,track,wt,cx,cy,sc,al):
    if al<=.01: return
    if (t,size) not in L: L[t,size]=label(t,size,track,wt)
    im,iw=L[t,size]; sc*=min(1,W*.80/iw) if V else 1; im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR)
    h,w=im.shape[:2]; x,y=int(cx-w/2),int(cy-h/2); X0,Y0,X1,Y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if X1<=X0 or Y1<=Y0: return
    p=im[Y0-y:Y1-y,X0-x:X1-x]; a=p[...,3:].astype(np.float32)*(al/255); r=img[Y0:Y1,X0:X1]; r[:]=(r*(1-a)+p[...,:3]*a).astype('uint8')
yy,xx=np.arange(H,dtype=np.float32)[:,None]/H,np.arange(W,dtype=np.float32)[None]/W
vg=1-.50*np.clip(((xx-.5)**2*1.5+(yy-.47)**2*1.5),0,1)**1.15*1.6; vg=vg*(1-(.55 if V else .30)*np.clip((yy-(.80 if V else .84))/.2,0,1)**1.2); VG=np.dstack([(np.clip(vg,0,1)*255).astype('uint8')]*3); del vg
def rays(out,g):
    s=cv2.resize(out,(W//8,H//8),interpolation=cv2.INTER_AREA); s=cv2.subtract(s,(120,120,120,0)); w,h=s.shape[1],s.shape[0]
    for st in(.05,.10,.20): 
        M=np.float32([[1+st,0,-w/2*st],[0,1+st,-h/2*st]]); s=cv2.addWeighted(s,.62,cv2.warpAffine(s,M,(w,h)),.62,0)
    return cv2.add(out,cv2.resize(cv2.convertScaleAbs(s,alpha=g),(W,H)))
def frame(fi):
    b=fi/FPS/B; s=next(q for q in reversed(S) if b>=q['start']-1e-6); u=min(b-s['start'],s['n']-1e-4); kb=s['kb']; k=(u-kb)*B if kb is not None else -9
    brk=bool(s.get('brk') and k<-1e-6); big=s['big']
    src=rd.get(s,float(s['f'](u)),float(s['d'](u))/B,brk); out,N=shoot(src,s,u)
    if N<=2: out=cv2.addWeighted(out,1.55,cv2.GaussianBlur(out,(0,0),1.9),-.55,0)
    e=float(np.exp(-k/.10)) if k>=0 else 0.
    if e>.06:
        out=rays(out,(.22 if big else .13)*e)
        c=(.016 if big else .010)*e                                              # radial chromatic aberration
        ch=list(cv2.split(out))
        for j,q in((2,1+c),(0,1-c)): ch[j]=cv2.warpAffine(ch[j],np.float32([[q,0,W/2*(1-q)],[0,q,H/2*(1-q)]]),(W,H),borderMode=cv2.BORDER_REFLECT_101)
        out=cv2.merge(ch)
        out=cv2.convertScaleAbs(out,alpha=1+(.08 if big else .04)*e)
    out=cv2.multiply(out,VG,scale=1/255)
    if brk: out=cv2.convertScaleAbs(out,alpha=.72+.18*sine(u/kb))
    if big and 0<=k<2/FPS-1e-6 and s['clip']!='base':                            # 2-frame impact frame
        g=cv2.cvtColor(out,cv2.COLOR_BGR2GRAY); g=cv2.convertScaleAbs(cv2.subtract(g,70),alpha=1.35); out=cv2.merge([cv2.convertScaleAbs(g,alpha=.92),g,g])
    ty=H*(.735 if V else .80); q=U if V else U
    if k>=0 and (s['text'] or s['num']):
        rem=(s['n']-u)*B; al=cl(k/.05)*cl((rem-.03)/.10); po=1+.35*np.exp(-k/.06)+.025*k; c=cam(s,u); jx,jy=c[6]*.35,c[7]*.35
        if rem<.12: jx=jy=0
        t=s['text'] or f"{s['num']:02d}"; tx=W*s['tp'][0] if 'tp' in s else W/2; ty=H*s['tp'][1] if 'tp' in s else ty
        put(out,t,int((150 if s['text'] else 230)*q),int(14*q),700,tx+jx,ty+jy,po,al)
        if s['num'] and s['text']: put(out,f"{s['num']:02d}",int(96*q),int(18*q),600,W/2+jx,ty+jy+135*q,1,al*cl((k-.05)/.08))
    if b<1.8:
        al=cl(b*B/.15)*cl((1.8-b)*B/.15); put(out,'CLINT',int(260*q),int(46*q),700,W/2,ty-20*q,1.12-.09*out5(b/1.8),al); put(out,'AWBS ENDURANCE',int(62*q),int(20*q),400,W/2,ty+150*q,1,al*cl((b*B-.15)/.2))
    r=(TOTAL-b)*B
    if r<.7: out=cv2.convertScaleAbs(out,alpha=max(0,r/.7))
    return out
if __name__=='__main__':
    m=sys.argv[2]
    if m in('stills','strip'):
        q=[round(float(v)*B*FPS) for v in sys.argv[4:]] if m=='stills' else [round(float(sys.argv[4])*B*FPS)+j*int(sys.argv[6]) for j in range(int(sys.argv[5]))]
        t0=time.time(); t=[]
        for i in q:
            f=cv2.resize(frame(i),None,fx=.1875 if V else .225,fy=.1875 if V else .225,interpolation=cv2.INTER_AREA); cv2.putText(f,f'{i/FPS/B:.2f}',(4,16),0,.5,(0,255,255),1,cv2.LINE_AA); t.append(f)
        print(f'{(time.time()-t0)/len(q)*1000:.0f} ms/frame'); c=7 if V else 3
        while len(t)%c: t.append(np.zeros_like(t[0]))
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(t[i:i+c]) for i in range(0,len(t),c)]),[1,90])
    else:
        with open(sys.argv[5],'wb') as o:
            for i in range(int(sys.argv[3]),int(sys.argv[4])):
                ok,j=cv2.imencode('.jpg',frame(i),[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); assert ok; o.write(j)
