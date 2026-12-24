# painted storm sky dome (equirect), layered billow clouds lit from a lightning core
import numpy as np, cv2
W,H=4096,1024   # upper hemisphere + a bit: v from +75deg to -10deg
rng=np.random.default_rng(7)
az=np.linspace(-np.pi,np.pi,W,endpoint=False); el=np.radians(np.linspace(80,-10,H))
A,E=np.meshgrid(az,el)
# 3D dir noise -> no seam
D=np.stack([np.cos(E)*np.cos(A),np.cos(E)*np.sin(A),np.sin(E)*1.9],-1).astype(np.float32)
N=48; vol=rng.random((N,N,N)).astype(np.float32)
def noise(P):
    P=P%N; i=np.floor(P).astype(np.int32); f=P-i; f=f*f*(3-2*f); j=(i+1)%N; i%=N
    x0,y0,z0=i[...,0],i[...,1],i[...,2];x1,y1,z1=j[...,0],j[...,1],j[...,2];fx,fy,fz=f[...,0],f[...,1],f[...,2]
    a=vol[x0,y0,z0]*(1-fx)+vol[x1,y0,z0]*fx; b=vol[x0,y1,z0]*(1-fx)+vol[x1,y1,z0]*fx
    c=vol[x0,y0,z1]*(1-fx)+vol[x1,y0,z1]*fx; d=vol[x0,y1,z1]*(1-fx)+vol[x1,y1,z1]*fx
    return (a*(1-fy)+b*fy)*(1-fz)+(c*(1-fy)+d*fy)*fz
def bil(P,o=6):  # billowy cauliflower noise
    s=0;a=.5;t=0
    for k in range(o):
        s=s+a*(1-np.abs(2*noise(P*2**k+17*k)-1)); t+=a; a*=.52
    return s/t
def fb(P,o=5):
    s=0;a=.5;t=0
    for k in range(o): s=s+a*noise(P*2**k+31*k); t+=a; a*=.5
    return s/t
w=np.stack([fb(D*2.0+5,3),fb(D*2.0+11,3),fb(D*2.0+23,3)],-1)-.5
P=D*1.7+w*.45+20
h=bil(P); cov=fb(D*1.4+40,4)
dens=np.clip((h*.65+cov*.75-.70)/.32,0,1); dens=dens*dens*(3-2*dens)
# light: gradient of height toward the light -> painted relief
h=h.astype(np.float32)
g=cv2.GaussianBlur(h,(0,0),2.0); gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=5)/16; gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=5)/16
h=h.astype(np.float32); A=A.astype(np.float32); E=E.astype(np.float32); cov=cov.astype(np.float32); dens=dens.astype(np.float32)
cores=[(-.35,.42,1.0),(2.3,.35,.7),(-2.2,.5,.55),(1.1,.6,.35)]
light=np.zeros_like(h); rel=np.zeros_like(h)
for a0,e0,s in cores:
    da=(A-a0+np.pi)%(2*np.pi)-np.pi; de=E-e0; r=np.sqrt(da**2+(de*1.3)**2)
    L=s*np.exp(-(r/.62)**2)+s*.35*np.exp(-(r/1.4)**2); light+=L
    rel+=L*(gx*da/(r+.05)-gy*de/(r+.05))
shade=np.clip(.5-6.0*rel-3.2*gy,0,1)
def c(h): return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)],np.float32)**2.2
deep,mid,hi,glow,pur=c('05091f'),c('1c3f8f'),c('9fc4ff'),c('dcecff'),c('4b2f8a')
sky=deep*(1-.4*E[...,None])+c('10255e')*np.exp(-(E/.35)**2)[...,None]
base=mid*(.25+.9*shade[...,None])+pur*(.55*(1-shade))[...,None]*(.4+.6*cov[...,None])
lit=base*(.35+1.5*light[...,None])+hi*(np.clip(light*shade*1.25-.12,0,2)**1.5)[...,None]
img=sky*(1-dens[...,None])+lit*dens[...,None]
img+=glow*(np.clip(light,0,1)**3*.55)[...,None]
# warm strip on the horizon
warm=c('ff7a35')*(np.exp(-((E-.03)/.055)**2)*np.clip(np.cos(A-1.7),0,1)**3*(.5+.8*cov))[...,None]*.9
img+=warm
# lightning bolts
bolt=np.zeros((H,W),np.float32)
def strike(x,y,ang,L,wd,dep=0):
    n=int(L/11); pts=[(x,y)]
    for k in range(n):
        ang+=rng.normal(0,.16); ang=ang*.94+(np.pi/2)*.06; j=ang+rng.choice([-1,1])*rng.uniform(.25,1.05); q=rng.uniform(7,17); x+=np.cos(j)*q; y+=np.sin(j)*q; pts.append((x,y))
        if dep<2 and rng.random()<.10: strike(x,y,ang+rng.choice([-1,1])*rng.uniform(.4,.9),L*(1-k/n)*.55,wd*.5,dep+1)
    q=np.array(pts,np.float32); cv2.polylines(bolt,[np.round(q*8).astype(np.int32)],False,float(min(1,.35+wd/5)),max(1,int(round(wd))),cv2.LINE_AA,3)
def px(a,e): return (a+np.pi)/(2*np.pi)*W,(80-np.degrees(e))/90*H
for a0,e0,s in cores[:3]:
    for _ in range(2): x,y=px(a0+rng.normal(0,.12),e0+.5); strike(x,y,np.pi/2+rng.normal(0,.25),700,4.2*s**.5)
np.save('tex/bolt.npy',bolt.astype(np.float16))
gl=sum(cv2.GaussianBlur(bolt,(0,0),s)*k for s,k in((3,1.2),(14,2.6),(50,5)))
B=bolt[...,None]*np.array([3.2,3.6,4.2],np.float32)+gl[...,None]*c('7fb2ff')
cv2.imwrite('tex/bolts.hdr',B[...,::-1].astype(np.float32)); cv2.imwrite('tex/sky.hdr',img[...,::-1].astype(np.float32))
cv2.imwrite('tex/sky.jpg',np.clip(((img+B)[...,::-1])**(1/2.2)*255,0,255).astype(np.uint8))
