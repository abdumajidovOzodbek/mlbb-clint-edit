# 3D part 1: T=0..10.84 s  (video 4.40..15.24)
import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from vfx import *
bpy.ops.wm.open_mainfile(filepath=R0+'bl/base.blend'); s=bpy.context.scene; D=10.90
map_mats(tint=(.46,.76,1.28),gain=.78); bg,b2,bolt=world(rot=.0,strength=.62); s.world.cycles.sampling_method='NONE'
key_=light('SUN','key',(0,0,50),(.50,.72,1.0),1.35,.02,target=(-14,-16,20))
SC=1.3; V3=Vector
SL=2.09; HIT=5.07
L0=V3((-5.0,-4.9,0)); M0=V3((-3.4,-3.3,0)); S0=V3((-6.5,-3.5,0))
face=135
# ---- Lapu-Lapu
lp=Hero('lapu'); lp.root.scale=(SC,)*3; hero_mats(lp)
lp.bscale={'Bip001 Prop1':lambda t: 1.0+.42*smooth((t-1.80)/.22)}
tlL=[(0,'skill3',[(0,.0),(.28,.10),(.38,.13),(.62,.30),(1.25,.60),(1.62,.72),(SL-.03,.95),(2.40,1.04),(3.2,1.75)],0),
     (2.52,'skill2_1',[(2.52,.0),(2.72,.08),(3.08,.38),(3.9,1.15)],.30),
     (3.44,'attack1_1',[(3.44,.0),(3.58,.03),(3.83,.26),(4.6,.95)],.24),
     (4.05,'attack2_1',[(4.05,.0),(4.17,.03),(4.42,.27),(5.2,.95)],.24),
     (4.58,'attack4_1',[(4.58,.0),(4.72,.03),(HIT,.35),(5.5,.50),(8.15,.74),(8.80,1.08),(9.3,1.24)],.20),
     (9.08,'skill3',[(9.08,.0),(9.36,.10),(9.47,.13),(9.68,.30),(10.12,.60),(10.44,.72),(10.80,.95),(11,.97)],.24)]
LO2,TD2,YH=9.46,10.80,150
posL0=[(0,L0),(2.7,L0),(3.05,L0+V3((.35,.35,0))),(3.5,L0+V3((.2,.2,0))),(3.8,L0+V3((.55,.5,0))),(4.66,L0+V3((.7,.65,0))),(HIT,L0+V3((1.0,.95,0)))]
yawL=[(0,face-22),(.30,face-14),(SL-.06,face,'s'),(8.9,face),(9.40,YH,'s'),(11,YH)]
# the leap: crouch -> push off -> arc -> short hang -> dive. The hips are driven along one clean curve, the clip only gives the pose.
LO,TD=.36,SL-.02
def hipo(t): return Matrix.Rotation(math.radians(pw(yawL,t)),4,'Z').to_3x3()@((lp.arm.matrix_basis@lp.fk(lp.raw(tlL,t))['Bip001 Pelvis'].translation)*SC)
HB=L0+hipo(TD); HA=HB-V3((1,1,0)).normalized()*3.1; ZT=5.3; z0=hipo(LO).z
def leap(t):
    if t>=TD: return V3(pw(posL0,t))
    o=hipo(t); g=HA+V3((0,0,0))
    if t<=LO: return V3((g.x-o.x,g.y-o.y,0))
    k=(t-LO)/(TD-LO); h=HA.lerp(HB,k)
    if t<1.34: z=ZT-(ZT-z0)*(1-(t-LO)/(1.34-LO))**2.5
    elif t<1.52: z=ZT
    else: z=ZT-(ZT-HB.z)*((t-1.52)/(TD-1.52))**2.3
    return V3((h.x-o.x,h.y-o.y,z-o.z))
T9=9.04; o9=hipo(T9); HA2=V3(pw(posL0,T9))+o9; HB2=V3((-3.95,-3.35,hipo(TD2).z)); z2=hipo(LO2).z; ZT2=3.5
_l1=leap
def leap(t):
    if t<T9: return _l1(t)
    o=hipo(t)
    if t<=LO2: return V3((HA2.x-o.x,HA2.y-o.y,0))
    k=min(1,(t-LO2)/(TD2-LO2)); h=HA2.lerp(HB2,k)
    if t<10.10: z=ZT2-(ZT2-z2)*(1-(t-LO2)/(10.10-LO2))**2.4
    elif t<10.24: z=ZT2
    elif t<TD2: z=ZT2-(ZT2-HB2.z)*((t-10.24)/(TD2-10.24))**2.3
    else: z=o.z
    return V3((h.x-o.x,h.y-o.y,z-o.z))
posL=[(f/60,leap(f/60),'l') for f in range(-2,int(D*60)+4)]
print('leap from',[round(x,2) for x in HA],'to',[round(x,2) for x in HB])
lp.bake(tlL,0,D,posL,yawL)
# ---- Martis
mt=Hero('martis'); mt.root.scale=(SC,)*3; hero_mats(mt,gain=1.7)
def slow(t): return pw([(HIT,0),(HIT+.30,.26,'l'),(HIT+1.0,.40,'l'),(7.9,.62,'l'),(8.4,1.0,'l'),(D,3,'l')],t)
tlM=[(0,'fight_idle',[(0,.2),(2,1.6),(3,1.95)],0),(SL+.02,'verigo',[(SL,.0),(2.9,.75)],.14),
     (2.60,'attack3',[(2.60,.0),(2.76,.03),(3.08,.31),(4.0,1.2)],.28),(3.46,'attack1',[(3.46,.0),(3.58,.03),(3.83,.27),(4.6,1.0)],.26),
     (4.06,'attack2',[(4.06,.0),(4.16,.03),(4.42,.30),(5.2,1.0)],.26),(4.56,'verigo',[(4.56,.0),(5.3,.6)],.28),(HIT+.03,'dead',[(HIT,.80),(HIT+.3,.90),(7.8,.96),(8.3,1.3),(8.7,1.55),(11,1.55)],.14),
     (8.98,'verigo',[(8.98,0),(12,3)],.42,True),(9.50,'run',[(9.50,0),(12,2.5)],.26,True),(10.22,'attack1',[(10.22,.0),(10.9,.24)],.28)]
C2=V3((-3.15,-2.0,0)); yto=lambda a,b: math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))+90
PIN=V3((-1.40,-1.40,1.75))
G_=lambda k:M0+V3((k,k,0))
posM=[(0,G_(0)),(SL,G_(0)),(2.45,G_(.75),'o'),(2.62,G_(.75)),(3.05,G_(.05)),(3.08,G_(.05)),(3.42,G_(.62),'o'),(3.54,G_(.62)),(3.81,G_(.12)),(3.83,G_(.12)),(4.12,G_(.60),'o'),(4.18,G_(.60)),(4.40,G_(.18)),(4.42,G_(.18)),(4.78,G_(.50),'o'),(HIT+.045,G_(.50)),
      (HIT+.28,V3((-2.3,-2.3,1.25)),'l'),(HIT+1.0,PIN,'o'),(7.9,PIN+V3((.10,.10,.16)),'l'),(8.5,V3((-1.60,-.45,.0)),'i'),(8.98,V3((-1.85,-.75,0)),'s'),(9.50,V3((-2.42,-1.32,0))),(10.80,V3((-2.45,-1.15,0)),'l')]
# keep the two bodies apart: measure hip distance on every frame and push Martis back smoothly where they would overlap
def hip(h,tl,pos,t):
    p=h.arm.matrix_basis@h.fk(h.raw(tl,t))['Bip001 Pelvis'].translation*1.0; return pw(pos,t)+Matrix.Rotation(math.radians(face if h is lp else face+180),4,'Z').to_3x3()@(p*SC)
u_=V3((1,1,0)).normalized(); ts=[2.4+i/30 for i in range(int((HIT-2.4)*30)+1)]
gap=np.array([(hip(mt,tlM,posM,t)-hip(lp,tlL,posL,t)).dot(u_) for t in ts]); need=np.clip(1.62-gap,0,None); print('min gap before',round(gap.min(),2))
need=np.array([need[max(0,i-3):i+4].max() for i in range(len(need))]); kr=np.exp(-.5*(np.arange(-6,7)/2.4)**2); kr/=kr.sum(); need=np.convolve(np.pad(need,6,'edge'),kr,'valid')
pm0=list(posM); push=lambda t: float(np.interp(t,[2.2]+ts+[HIT+.28],[0]+list(need)+[0]))
posM=[(f/60,V3(pw(pm0,f/60))+u_*push(f/60),'l') for f in range(-2,int(D*60)+4)]
print('min gap after',round(min((hip(mt,tlM,posM,t)-hip(lp,tlL,posL,t)).dot(u_) for t in ts),2))
yawM=[(0,face+180),(8.98,face+180),(9.5,325),(D,325)]
tiltM=[(0,(0,0)),(HIT,(0,0)),(HIT+.3,(-14,0),'l'),(HIT+1.0,(-24,8),'o'),(7.9,(-30,12),'l'),(8.5,(10,0)),(9.2,(0,0))]
def arm_(k):
    def f(t):
        a=pw([(0,14),(SL,14),(2.45,50,'o'),(2.70,30),(2.92,92),(3.10,84),(3.40,22),(3.52,24),(3.70,94),(3.87,86),(4.08,24),(4.14,26),(4.30,96),(4.46,88),(4.80,18),(HIT,26),(HIT+.14,70,'o'),(HIT+1.0,58),(7.9,66),(8.5,30),(9.4,24),(9.9,62),(D,96)],t)
        q=pw([(2.70,0),(2.92,-28),(3.10,38,'l'),(3.40,0),(3.52,0),(3.70,-28),(3.87,38,'l'),(4.08,0),(4.14,0),(4.30,-28),(4.46,38,'l'),(4.80,0)],t)
        return (a*(1 if k else .86),q)
    return f
mt.arms={'R':arm_(1),'L':arm_(0)}
mt.bake(tlM,0,D,posM,yawM,tiltM)
# ---- Sun and his two doubles (three on screen at 8.7 s of the clip): all are blown off their feet and stay on the floor
FL=.72
def mk_sun(i,S0,bd_,yaw,lag,far,idle,goal,rs):
    S0=V3(S0); bd_=V3(bd_).normalized(); h=Hero('sun','sun%d'%i); h.root.scale=(SC,)*3; hero_mats(h,gain=1.25); s0=SL+lag
    tl=[(0,'fight_idle',[(0,idle),(3,idle+3)],0,True),(s0,'dead',[(s0,.25),(s0+.30,.62),(s0+FL,1.0),(s0+FL+.5,1.45),(D,1.5)],.12),(rs,'verigo',[(rs,.2),(rs+3,3.2)],.46,True),(rs+.56,'run',[(rs+.56,idle),(rs+4,idle+3.44)],.26,True),(10.05+lag,'attack1',[(10.05+lag,.0),(10.95,.36)],.30)]
    Lp=S0+bd_*(far+.5); goal=V3(goal); yr=yto(Lp,C2); yr=yaw+((yr-yaw+180)%360-180)
    def sp(t):
        if t<=s0: return S0+V3((0,2.6*(1-smooth((t-.95)/.75)),0)) if i==2 else S0
        if t>rs+.5: return Lp.lerp(goal,min(1,((t-rs-.5)/(TD2-rs-.5)))**1.25)
        x=min(1,(t-s0)/FL); y=min(1,max(0,(t-s0-FL)/.45)); return S0+bd_*(far*x+.5*(1-(1-y)**2))+V3((0,0,4*1.05*x*(1-x)))
    h.bake(tl,0,D,[(f/60,sp(f/60),'l') for f in range(-2,int(D*60)+4)],[(0,yaw),(rs,yaw),(rs+.5,yr),(D,yr)],[(0,(0,0)),(s0,(0,0)),(s0+.22,(-16,0)),(s0+FL,(0,0)),(D,(0,0))]); return h
sn=mk_sun(1,(-5.55,-2.35,0),(-.25,.97,0),34,.00,2.1,.0,(-4.35,-.35,0),8.86)
sn2=mk_sun(2,(-7.0,-3.9,0),(-1,.12,0),95,.04,1.9,.7,(-5.75,-2.55,0),8.72)
sn3=mk_sun(3,(-3.1,-1.1,0),(.50,.87,0),-20,.08,1.9,1.3,(-1.25,.30,0),8.94)
# Gord glides in for the last clash (he is the third kill)
gd=Hero('gord','gord'); gd.root.scale=(SC*1.6,)*3; hero_mats(gd,gain=1.6); gd.bscale={'Dummy002':lambda t:.001,'Dummy003':lambda t:.001}
G0,G1=V3((4.2,.9,0)),V3((-.75,-2.75,0)); gd.bake([(0,'fight_idle',[(0,0),(1.9,1.9)],0,True),(9.4,'run',[(9.4,0),(12,2.6)],.2,True),(10.2,'skill1',[(10.2,.1),(11.2,1.1)],.25)],0,D,[(0,G0),(9.30,G0),(10.65,G1,'o'),(D,G1)],[(0,yto(G0,C2)),(D,yto(G0,C2)-20)])
# ---------------- VFX
tp1=tips(lp,'Object003','Bip001 Prop1'); tp2=tips(lp,'Object002','Bip001 Prop2'); print('tips',tp1,tp2)
def TL(b,t0,t1,**k): tip,base=(tp1 if b=='Bip001 Prop1' else tp2); return trail(lp,tlL,posL,yawL,b,tip,base,t0,t1,**k)
P1,P2='Bip001 Prop1','Bip001 Prop2'
for o in lp.mesh:
    if o.name.startswith('Object002'):
        for f,hd in((-1,False),(int(SL*FPS)-1,False),(int(SL*FPS),True)): o.hide_render=hd; o.keyframe_insert('hide_render',frame=f)
TL(P1,1.80,SL,tail=.22,strength=9); TL(P2,1.80,SL,tail=.22,strength=9)
for a,b in((2.94,3.12),(3.66,3.88),(4.24,4.46),(4.88,HIT+.02)):
    TL(P1,a,b,tail=.17,strength=6)
mtip,mbase=tips(mt,'axll_wq','Bone034')
# martis red slashes (weapon verts mixed between both bones -> take the ones of each bone)
def wt(bn):
    b=mt.arm.data.bones[bn]; inv=b.matrix_local.inverted(); o=[x for x in mt.mesh if x.name.startswith('axll_wq')][0]; gi=o.vertex_groups[bn].index
    P=[inv@(mt.arm.matrix_world.inverted()@o.matrix_world@v.co) for v in o.data.vertices if any(g.group==gi and g.weight>.5 for g in v.groups)]; P.sort(key=lambda p:p.length); return P[-1],P[-1]*.3
for bn in('Bone034','Bone035b'):
    tip,base=wt(bn)
    for a,b in((2.95,3.10),(3.70,3.85),(4.29,4.44)): trail(mt,tlM,posM,yawM,bn,tip,base,a,b,cols=RED,tail=.13,strength=5)
# storm charge in the air: golden wisps round the hero + falling streak
C0=L0+V3((.75,.75,0))
gpos('fire',[(0,L0+V3((-1.2,-3.6,2.6))),(1.0,L0+V3((1.0,-2.4,4.6))),(1.75,L0+V3((2.0,-1.2,4.2))),(SL,C0+V3((0,0,.9))),(3.0,C0+V3((0,0,1.0))),(HIT-.02,L0+V3((1.6,1.6,1.4))),(6.2,L0+V3((1.6,1.6,1.0))),(9.5,L0+V3((1.6,1.6,1.0))),(10.7,C2+V3((0,0,1.6))),(D,C2+V3((0,0,1.4)))])
gkey('fire',[(0,3.0),(1.7,3.4),(SL-.03,2.6),(SL+.02,6),(SL+.35,4.2),(2.9,1.3),(3.05,1.0),(3.08,2.6),(3.3,1.0),(3.80,1.0),(3.83,2.6),(4.05,1.0),(4.38,1.0),(4.41,2.6),(4.6,1.0),(HIT-.02,1.0),(HIT+.02,6),(HIT+.4,3.4),(6.2,1.8),(8.0,1.3),(9.6,1.4),(10.5,1.8),(10.78,2.6),(10.82,7),(D,8)])
gpos('cy',[(0,V3((-2,-3,1)))]); gkey('cy',[(0,.5),(D,.5)])
# push-off: dust ring, stones and a few sparks where he leaves the ground
T0_=V3((HA.x,HA.y,0)); rk=bpy.data.materials.new('rock'); rk.use_nodes=True; rebuild(rk,None,None,flat=(.20,.22,.26),rim=.3,spec=.1)
shock(T0_,LO,.45,.3,2.6,GOLD,3.5); rocks(T0_,LO,14,4.6,.9,rk,seed=12); sparks(T0_+V3((0,0,.2)),LO,30,6,.45,seed=31)
# slam
ball(C0+V3((0,0,.4)),SL,.55,3.1,GOLD,4.5,sq=.8); ball(C0+V3((0,0,.4)),SL,.34,1.7,GOLD,5); ball(C0+V3((0,0,.4)),SL,.12,.8,[(0,(1,.5,.1)),(1,(1,.95,.8))],14); petals(C0+V3((0,0,.1)),SL,.50,22,4.2,GOLD,7,up=.9)
shock(C0,SL,.55,.6,6.5,GOLD,7); shock(C0,SL+.08,.60,.4,4.6,GOLD,5,seed=3); shock(C0,SL+.0,.36,.5,9,[(0,(.2,.4,1)),(1,(.9,.97,1))],3,z=.12,thick=.12,seed=5)
sparks(C0+V3((0,0,.3)),SL,120,13,.75,seed=3); sparks(C0+V3((0,0,.3)),SL,50,9,1.0,cols=CYAN,seed=9,tag='spc')
rocks(C0,SL,34,7.5,1.1,rk)
cracks(C0,SL,HIT+.3,2.9,GOLD,4.5,hold=.7)
disc_glow(C0,4.6,[(0,(1,.2,.02)),(1,(1,.55,.15))],[(SL,0),(SL+.05,1),(2.9,.45),(9.4,.25),(10.2,.2),(10.75,.3),(D,.6)],strength=.9)
# giant golden blade that falls with the slam (his ultimate)
src=[x for x in lp.mesh if x.name.startswith('Object003')][0]; gb=src.data.copy(); gb.materials.clear()
def bdg(N,K,M,val,ramp):
    lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.4; fd=val('fade',1); return ramp(M('ADD',M('MULTIPLY',lw.outputs['Facing'],.7),.35,clamp=True),GOLD),M('MULTIPLY',fd,3.2),M('MULTIPLY',fd,M('ADD',M('MULTIPLY',lw.outputs['Facing'],.7),.18),clamp=True)
gm=newmat('gblade',bdg); gb.materials.append(gm); co=[v.co.copy() for v in gb.vertices]; ce=sum(co,V3())/len(co)
import numpy as np
A=np.array([c-ce for c in co]); u,sv,vt=np.linalg.svd(A,full_matrices=False); ax=V3(vt[0]); q=ax.rotation_difference(V3((0,0,1))); 
for v,c in zip(gb.vertices,co): v.co=q@(c-ce)
zz=[v.co.z for v in gb.vertices]; wide_low=np.mean([abs(v.co.x)+abs(v.co.y) for v in gb.vertices if v.co.z<min(zz)+.3*(max(zz)-min(zz))]); wide_hi=np.mean([abs(v.co.x)+abs(v.co.y) for v in gb.vertices if v.co.z>max(zz)-.3*(max(zz)-min(zz))]); flip=wide_low>wide_hi
for v in gb.vertices: v.co.z=(v.co.z-min(zz)) if not flip else (max(zz)-v.co.z)
G=bpy.data.objects.new('gblade',gb); s.collection.objects.link(G); G.visible_shadow=False; G.location=L0+V3((-.3,-.3,.5)); G.rotation_mode='QUATERNION'; G.scale=(3.0,)*3
for t,a in((1.86,-35),(SL,84),(SL+.5,86)): G.rotation_quaternion=Quaternion((0,0,1),math.radians(45))@Quaternion((0,1,0),math.radians(a)); G.keyframe_insert('rotation_quaternion',frame=t*FPS)
lin(G); vkey(gm,'fade',[(1.86,0),(1.95,1),(SL+.12,1),(SL+.42,0),(10.56,0),(10.64,1),(11,1)]); show(G,1.86,SL+.44)
G2=bpy.data.objects.new('gblade2',gb); s.collection.objects.link(G2); G2.visible_shadow=False; G2.location=HB2*1; G2.location.z=.5; G2.rotation_mode='QUATERNION'; G2.scale=(3.0,)*3
for t,a in((10.56,-35),(10.80,84),(D,86)): G2.rotation_quaternion=Quaternion((0,0,1),math.radians(YH-90))@Quaternion((0,1,0),math.radians(a)); G2.keyframe_insert('rotation_quaternion',frame=t*FPS)
lin(G2); show(G2,10.56,D+1)
shock(V3((HA2.x,HA2.y,0)),LO2,.45,.3,2.6,GOLD,3.5,seed=14); rocks(V3((HA2.x,HA2.y,0)),LO2,14,4.6,.9,rk,seed=15); sparks(V3((HA2.x,HA2.y,.2)),LO2,30,6,.45,seed=33)
ball(C2+V3((0,0,.5)),10.79,.30,4.6,GOLD,6); ball(C2+V3((0,0,.5)),10.79,.20,2.6,[(0,(1,.5,.1)),(1,(1,.95,.8))],12); shock(C2,10.79,.5,.6,7,GOLD,7,seed=16)
TL(P1,10.62,10.80,tail=.09,strength=4)
# clash hits
for t in(3.08,3.83,4.42):
    c=hip(lp,tlL,posL,t).lerp(hip(mt,tlM,posM,t),.56); c.z=1.5; ball(c,t,.20,.8,GOLD,12); petals(c,t,.20,9,1.5,GOLD,8,seed=int(t*7),up=1.0,w=.07); sparks(c,t,34,8,.38,seed=int(t*9),up=.8,g=6)
# the big hit
HP=L0+V3((1.75,1.75,1.5)); W=[(0,(1,.35,.05)),(.5,(1,.8,.35)),(1,(1,1,.95))]
ball(HP,HIT,.20,1.0,GOLD,5); petals(HP,HIT,.42,26,3.4,W,5,seed=5,up=1.6,w=.055,axis=(1,1,.3)); shock(HP+V3((.9,.9,.2)),HIT+.03,.42,.3,4.4,GOLD,3.2,z=0,thick=.3,normal=(1,-.15,.35)); shock(L0+V3((1.7,1.7,0)),HIT,.5,.4,5,GOLD,6)
sparks(HP,HIT,130,17,.62,cols=W,seed=21,up=1.0,g=3,axis=(1,1,.35),spread=1.3,tag='spw',slow=slow,stretch=6); rocks(L0+V3((1.7,1.7,0)),HIT,18,6,1.0,rk,seed=8,slow=slow)
IMP=V3((-1.0,-1.0,2.9)); shock(IMP,HIT+.46,.8,.3,3.0,CYAN,3,z=0,thick=.25,normal=(1,-.1,.2),seed=4)
cracks(L0+V3((1.1,1.0,0)),HIT,D,2.3,GOLD,4.2,seed=11,hold=.8)
# atmosphere
embers((-4.5,-5,3),(9,8,3),90,0,D,CYAN,2.2,'emc',r=(.007,.022)); embers((-4.5,-5,2.5),(6,6,2.5),70,SL,D,GOLD,3.5,'emg',r=(.006,.018),seed=6,vz=.9)
# name in light on the pit floor and standing by the turret
text3d('UNDISPUTED.',(-3.0,.20,1.05),(90,0,45),.74,(.10,.80,1.0),3.6,'CinzelDecorative-Black.ttf',extr=.04,tag='txt2',keys=[(0,0),(HIT+.2,0),(HIT+.8,1),(7.55,1),(7.95,0)])
# storm flashes
bs=bolt.inputs['Scale']
for t,v in((0,1),(.30,1),(.34,2.6),(.44,.8),(.50,2.0),(.8,1),(1.28,1),(1.31,2.8),(1.5,1),(HIT,.7),(6.35,.5),(6.38,2.8),(6.5,.7),(6.56,2.2),(6.9,.6),(7.5,.6),(7.53,2.2),(7.8,.7),(D,.7)): bs.default_value=v; bs.keyframe_insert('default_value',frame=t*FPS)
for t,v in((0,1.35),(.30,1.35),(.34,2.6),(.6,1.35),(1.28,1.35),(1.31,2.5),(1.6,1.35),(6.35,1.35),(6.38,2.5),(6.9,1.35),(7.5,1.35),(7.53,2.2),(7.8,1.35)): key_.data.energy=v; key_.data.keyframe_insert('energy',frame=t*FPS)
# ---------------- camera
cm=cam()
def bone_w(h,tl,pos,yaw,bn,t):
    M=h.fk(h.pose(tl,t)); return (Matrix.Translation(Vector(pw(pos,t)))@Matrix.Rotation(math.radians(pw(yaw,t)),4,'Z')@Matrix.Scale(SC,4)@h.arm.matrix_basis@M[bn]).translation
chest={}
def ch(t):
    k=round(t*30)
    for j in(k-2,k-1,k,k+1,k+2):
        if j not in chest: chest[j]=bone_w(lp,tlL,posL,yawL,'Bip001 Spine1',max(0,j/30))
    return sum((chest[j] for j in(k-2,k-1,k,k+1,k+2)),V3())/5
GR=L0+V3((.9,.9,1.0)); PT=V3((-2.50,-2.55,1.80)); LC=L0+V3((1.95,2.15,1.05))
az=[(0,-12),(.36,-20,'l'),(1.45,-66,'s'),(SL,-50,'s'),(2.50,-58,'l'),(3.25,-46,'s'),(4.35,-14,'s'),(HIT,-46,'s'),(6.0,-58,'o'),(7.85,-50,'l'),(8.50,-26,'s'),(9.46,-44,'l'),(10.84,-84,'s')]
el=[(0,9),(.36,3),(1.15,-12,'s'),(1.62,-11),(SL-.04,38,'s'),(2.5,36,'l'),(3.25,24,'s'),(4.4,20),(HIT,16),(6.0,-7,'s'),(7.85,-5,'l'),(8.45,9,'s'),(9.46,13),(10.15,14),(10.80,50,'s'),(D,50)]
di=[(0,2.6),(.34,5.6,'O'),(1.0,7.4,'s'),(1.62,6.9),(SL,12.8),(2.6,11.8,'l'),(3.25,8.0,'s'),(4.35,8.2),(4.85,9.6,'s'),(HIT,9.0),(6.0,7.2),(7.85,6.7,'l'),(8.50,8.6,'s'),(9.46,9.8),(10.10,12.6),(10.30,12.4),(10.84,11.0)]
fv=[(0,46),(.4,52),(1.62,54),(SL,50),(HIT,50),(6.1,62),(7.85,58),(8.45,50),(D,50)]
rl=[(0,-8),(.36,3,'o'),(1.0,-3),(1.62,4),(SL,-3),(3.0,5),(4.0,-2),(HIT,-3),(6.1,4),(7.8,2.5),(8.45,-2),(10.84,0)]
def tgt(t):
    a=ch(t)
    if t<1.70: return a+V3((0,0,.15))
    if t<SL: return a.lerp(GR,smooth((t-1.70)/(SL-1.70)))
    if t>8.6:
        w=smooth((t-8.6)/.8); q=V3((LC.x,LC.y,LC.z)).lerp(V3((-3.7,-2.5,.95)),smooth((t-8.6)/1.8)); return q+V3((0,0,w*.56*max(0,a.z-1.35)))
    return pw([(SL,GR),(3.0,GR+V3((.15,.15,.2))),(4.45,GR+V3((.25,.25,.35))),(4.88,GR+V3((.3,.3,1.0)),'s'),(HIT,GR+V3((.5,.5,.35)),'i'),(HIT+.55,PT,'s'),(7.80,PT+V3((0,0,.12)),'l'),(8.40,LC,'s'),(10.84,LC+V3((0,0,.05)))],t)
rng=np.random.default_rng(4); ph=rng.uniform(0,6.28,(6,4))
def hand(t,i): return sum(math.sin(t*w+ph[i,k])*a for k,(w,a) in enumerate(((1.7,.5),(3.1,.3),(5.3,.14),(9.1,.05))))
def shake(t):
    v=0
    for t0,a,dc in((SL,1.0,.16),(3.08,.28,.09),(3.83,.28,.09),(4.42,.28,.09),(HIT,.8,.15),(LO2,.25,.08),(10.80,.8,.15)):
        if t>=t0: v+=a*math.exp(-(t-t0)/dc)
    return v
for f in range(-2,int(D*FPS)+3):
    t=max(0,f/FPS); A=math.radians(pw(az,t)); E=math.radians(pw(el,t)); d=pw(di,t); g=tgt(t); k=.05 if t>5.6 else .11; sh=shake(t)
    off=V3((hand(t,0),hand(t,1),hand(t,2)*.7))*k*min(1,d/6)
    S=V3((math.sin(f*2.9),math.sin(f*3.7+1),math.sin(f*4.3+2)))*sh*.22
    p=g+V3((math.cos(E)*math.cos(A),math.cos(E)*math.sin(A),math.sin(E)))*d+off+S; p.z=max(p.z,.35)
    look(cm,p,g+off*.5+S*.6,pw(rl,t)+hand(t,3)*.8+sh*1.6*math.sin(f*3.3)); cm.data.angle=math.radians(pw(fv,t)+sh*2.0)
    cm.keyframe_insert('location',frame=f); cm.keyframe_insert('rotation_quaternion',frame=f); cm.data.keyframe_insert('lens',frame=f)
pq=None
fc=[c for c in fcs(cm) if c.data_path=='rotation_quaternion']; n=len(fc[0].keyframe_points)
for i in range(1,n):
    a=[c.keyframe_points[i-1].co[1] for c in fc]; b=[c.keyframe_points[i].co[1] for c in fc]
    if sum(x*y for x,y in zip(a,b))<0:
        for c in fc: c.keyframe_points[i].co[1]*=-1
lin(cm); lin(cm.data)
cull_embers(cm,D); s.frame_start=0; s.frame_end=int(D*FPS); fastcycles()
bpy.ops.wm.save_as_mainfile(filepath=R0+'bl/fight.blend'); print('SAVED',len(bpy.data.objects))
