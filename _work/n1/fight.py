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
tlL=[(0,'skill3',[(0,.40),(1.2,.60),(1.72,.72),(SL-.03,.95),(2.6,1.05),(2.75,1.2)],0),
     (2.66,'skill2_1',[(2.66,.02),(3.06,.40),(3.2,.50),(3.5,.80)],.10),
     (3.48,'attack1_1',[(3.48,.0),(3.77,.25),(3.90,.37),(4.12,.62)],.10),
     (4.10,'attack2_1',[(4.10,.0),(4.38,.27),(4.5,.40),(4.66,.8)],.10),
     (4.64,'attack4_1',[(4.64,.0),(4.90,.20),(HIT,.36),(5.5,.50),(8.75,.86),(10.0,1.18),(10.9,1.26)],.08)]
posL=[(0,L0+V3((-.2,-.2,2.3))),(1.72,L0+V3((0,0,2.5))),(SL-.02,L0,'i'),(2.7,L0),(3.05,L0+V3((.35,.35,0))),(3.5,L0+V3((.2,.2,0))),(3.8,L0+V3((.55,.5,0))),(4.66,L0+V3((.7,.65,0))),(HIT,L0+V3((1.0,.95,0)))]
yawL=[(0,26),(1.70,104),(SL-.06,face,'s'),(11,face)]
lp.bake(tlL,0,D,posL,yawL)
# ---- Martis
mt=Hero('martis'); mt.root.scale=(SC,)*3; hero_mats(mt,gain=1.7)
def slow(t): return pw([(HIT,0),(HIT+.30,.26,'l'),(HIT+1.0,.40,'l'),(7.9,.62,'l'),(8.4,1.0,'l'),(D,3,'l')],t)
tlM=[(0,'fight_idle',[(0,.2),(2,1.6)],0),(SL,'verigo',[(SL,.1),(2.7,.6)],.07),(2.72,'attack3',[(2.72,.05),(3.02,.32),(3.2,.5)],.12),(3.14,'verigo',[(3.14,0),(3.45,.3)],.06),(3.42,'skill1',[(3.42,.25),(3.78,.62),(3.9,.7)],.12),
     (3.84,'verigo',[(3.84,.1),(4.1,.4)],.06),(4.06,'attack1',[(4.06,.05),(4.36,.27),(4.45,.35)],.10),(4.44,'verigo',[(4.44,.0),(HIT,.5)],.06),(HIT+.05,'dead',[(HIT,.80),(HIT+.3,.90),(7.8,.96),(8.3,1.3)],.12)]
PIN=V3((-1.40,-1.40,1.75))
posM=[(0,M0),(SL,M0),(2.35,M0+V3((.55,.55,0)),'o'),(2.72,M0+V3((.55,.55,0))),(3.02,M0+V3((-.05,-.05,0))),(3.14,M0),(3.4,M0+V3((.6,.6,0)),'o'),(3.78,M0+V3((.05,.05,0))),(3.84,M0+V3((.05,.05,0))),(4.08,M0+V3((.5,.5,0)),'o'),(4.36,M0+V3((.15,.15,0))),(4.46,M0+V3((.15,.15,0))),(4.7,M0+V3((.42,.42,0)),'o'),(HIT+.045,M0+V3((.42,.42,0))),
      (HIT+.28,V3((-2.3,-2.3,1.25)),'l'),(HIT+1.0,PIN,'o'),(7.9,PIN+V3((.10,.10,.16)),'l'),(8.5,V3((-2.3,-1.0,.0)),'i')]
yawM=[(0,face+180),(D,face+180)]
tiltM=[(0,(0,0)),(HIT,(0,0)),(HIT+.3,(-14,0),'l'),(HIT+1.0,(-24,8),'o'),(7.9,(-30,12),'l'),(8.5,(10,0))]
mt.bake(tlM,0,D,posM,yawM,tiltM)
# ---- Sun: thrown away by the slam, watches from behind, comes back for one jump and gets cut
sn=Hero('sun'); sn.root.scale=(SC,)*3; hero_mats(sn,gain=1.25)
tlS=[(0,'fight_idle',[(0,0),(2,1.9)],0),(SL,'dead',[(SL,.30),(2.5,.86),(2.8,1.0),(D,1.5)],.06)]
posS=[(0,S0),(SL,S0),(2.12,S0+V3((-.3,.2,.3))),(2.62,S0+V3((-6.5,4.6,1.2)),'o'),(D,S0+V3((-6.5,4.6,1.2)))]
yawS=[(0,85),(D,85)]
sn.bake(tlS,0,D,posS,yawS,[(0,(0,0)),(SL,(0,0)),(SL+.2,(0,0)),(D,(0,0))])
# ---------------- VFX
tp1=tips(lp,'Object003','Bip001 Prop1'); tp2=tips(lp,'Object002','Bip001 Prop2'); print('tips',tp1,tp2)
def TL(b,t0,t1,**k): tip,base=(tp1 if b=='Bip001 Prop1' else tp2); return trail(lp,tlL,posL,yawL,b,tip,base,t0,t1,**k)
P1,P2='Bip001 Prop1','Bip001 Prop2'
for o in lp.mesh:
    if o.name.startswith('Object002'):
        for f,hd in((-1,False),(int(SL*FPS)-1,False),(int(SL*FPS),True)): o.hide_render=hd; o.keyframe_insert('hide_render',frame=f)
TL(P1,1.80,SL,tail=.22,strength=9); TL(P2,1.80,SL,tail=.22,strength=9)
for a,b in((2.78,3.10),(3.55,3.86),(4.18,4.44),(4.86,HIT+.02)):
    TL(P1,a,b,tail=.17,strength=6)
mtip,mbase=tips(mt,'axll_wq','Bone034')
# martis red slashes (weapon verts mixed between both bones -> take the ones of each bone)
def wt(bn):
    b=mt.arm.data.bones[bn]; inv=b.matrix_local.inverted(); o=[x for x in mt.mesh if x.name.startswith('axll_wq')][0]; gi=o.vertex_groups[bn].index
    P=[inv@(mt.arm.matrix_world.inverted()@o.matrix_world@v.co) for v in o.data.vertices if any(g.group==gi and g.weight>.5 for g in v.groups)]; P.sort(key=lambda p:p.length); return P[-1],P[-1]*.3
for bn in('Bone034','Bone035b'):
    tip,base=wt(bn)
    for a,b in((2.84,3.08),(3.56,3.82),(4.18,4.40)): trail(mt,tlM,posM,yawM,bn,tip,base,a,b,cols=RED,tail=.13,strength=5)
# storm charge in the air: golden wisps round the hero + falling streak
C0=L0+V3((.75,.75,0))
gpos('fire',[(0,L0+V3((.6,-2.0,4.0))),(1.0,L0+V3((1.4,-1.8,4.0))),(1.75,L0+V3((2.0,-1.2,4.2))),(SL,C0+V3((0,0,.9))),(3.0,C0+V3((0,0,1.0))),(HIT-.02,L0+V3((1.6,1.6,1.4))),(6.2,L0+V3((1.6,1.6,1.0))),(D,L0+V3((1.6,1.6,.7)))])
gkey('fire',[(0,3.0),(1.7,3.4),(SL-.03,2.6),(SL+.02,6),(SL+.35,4.2),(2.9,1.3),(3.05,1.0),(3.08,2.6),(3.3,1.0),(3.80,1.0),(3.83,2.6),(4.05,1.0),(4.38,1.0),(4.41,2.6),(4.6,1.0),(HIT-.02,1.0),(HIT+.02,6),(HIT+.4,3.4),(6.2,1.8),(8.0,1.3),(9.6,1.4),(10.2,2.2),(10.7,4.6),(D,5.2)])
gpos('cy',[(0,V3((-2,-3,1)))]); gkey('cy',[(0,.5),(D,.5)])
# slam
ball(C0+V3((0,0,.4)),SL,.55,3.1,GOLD,4.5,sq=.8); ball(C0+V3((0,0,.4)),SL,.34,1.7,GOLD,5); ball(C0+V3((0,0,.4)),SL,.12,.8,[(0,(1,.5,.1)),(1,(1,.95,.8))],14); petals(C0+V3((0,0,.1)),SL,.50,22,4.2,GOLD,7,up=.9)
shock(C0,SL,.55,.6,6.5,GOLD,7); shock(C0,SL+.08,.60,.4,4.6,GOLD,5,seed=3); shock(C0,SL+.0,.36,.5,9,[(0,(.2,.4,1)),(1,(.9,.97,1))],3,z=.12,thick=.12,seed=5)
sparks(C0+V3((0,0,.3)),SL,120,13,.75,seed=3); sparks(C0+V3((0,0,.3)),SL,50,9,1.0,cols=CYAN,seed=9,tag='spc')
rk=bpy.data.materials.new('rock'); rk.use_nodes=True; rebuild(rk,None,None,flat=(.20,.22,.26),rim=.3,spec=.1); rocks(C0,SL,34,7.5,1.1,rk)
cracks(C0,SL,HIT+.3,2.9,GOLD,4.5,hold=.7)
disc_glow(C0,4.6,[(0,(1,.2,.02)),(1,(1,.55,.15))],[(SL,0),(SL+.05,1),(2.9,.45),(9.4,.25),(10.2,.45),(10.75,1.0),(D,1.0)],strength=.9)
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
lin(G); vkey(gm,'fade',[(1.86,0),(1.95,1),(SL+.12,1),(SL+.42,0)]); show(G,1.86,SL+.44)
show_=[(o.keyframe_insert('hide_render',frame=0),setattr(o,'hide_render',True),o.keyframe_insert('hide_render',frame=int(2.62*FPS))) for o in sn.mesh]
# clash hits
for t,p in((3.08,(1.3,1.3,1.55)),(3.83,(1.35,1.35,1.45)),(4.42,(1.35,1.35,1.6))):
    c=L0+V3(p); ball(c,t,.20,.8,GOLD,12); petals(c,t,.20,9,1.5,GOLD,8,seed=int(t*7),up=1.0,w=.07); sparks(c,t,34,8,.38,seed=int(t*9),up=.8,g=6)
# the big hit
HP=L0+V3((1.75,1.75,1.5)); W=[(0,(1,.35,.05)),(.5,(1,.8,.35)),(1,(1,1,.95))]
ball(HP,HIT,.20,1.0,GOLD,5); petals(HP,HIT,.42,26,3.4,W,5,seed=5,up=1.6,w=.055,axis=(1,1,.3)); shock(HP+V3((.9,.9,.2)),HIT+.03,.42,.3,4.4,GOLD,3.2,z=0,thick=.3,normal=(1,-.15,.35)); shock(L0+V3((1.7,1.7,0)),HIT,.5,.4,5,GOLD,6)
sparks(HP,HIT,130,17,.62,cols=W,seed=21,up=1.0,g=3,axis=(1,1,.35),spread=1.3,tag='spw',slow=slow,stretch=6); rocks(L0+V3((1.7,1.7,0)),HIT,18,6,1.0,rk,seed=8,slow=slow)
IMP=V3((-1.0,-1.0,2.9)); shock(IMP,HIT+.46,.8,.3,3.0,CYAN,3,z=0,thick=.25,normal=(1,-.1,.2),seed=4)
cracks(L0+V3((1.1,1.0,0)),HIT,D,2.3,GOLD,4.2,seed=11,hold=.8)
# atmosphere
embers((-4.5,-5,3),(9,8,3),90,0,D,CYAN,2.2,'emc',r=(.007,.022)); embers((-4.5,-5,2.5),(6,6,2.5),70,SL,D,GOLD,3.5,'emg',r=(.006,.018),seed=6,vz=.9)
# name in light on the pit floor and standing by the turret
text3d('UNDISPUTED.',(-2.66,.54,.95),(90,0,45),.80,(.10,.80,1.0),3.6,'CinzelDecorative-Black.ttf',extr=.04,tag='txt2',keys=[(0,0),(HIT+.2,0),(HIT+.8,1),(7.9,1),(8.3,0)])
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
GR=L0+V3((.9,.9,1.0)); PT=V3((-2.25,-2.25,1.95)); LC=L0+V3((1.55,1.75,.95))
az=[(0,-122),(.38,-104,'o'),(1.72,-30,'s'),(SL,-66),(2.50,-80,'l'),(3.25,-46,'s'),(4.35,-14,'s'),(HIT,-46,'s'),(6.0,-58,'o'),(7.85,-41,'l'),(8.45,-6,'s'),(10.84,-84,'l')]
el=[(0,26),(.38,-6,'o'),(1.0,-13),(1.70,-12),(SL-.04,38,'s'),(2.5,36,'l'),(3.25,24,'s'),(4.4,20),(HIT,16),(6.0,-7,'s'),(7.85,-5,'l'),(8.45,8,'s'),(10.84,48,'s')]
di=[(0,1.5),(.40,7.6,'O'),(1.72,6.6),(SL,11.8),(2.6,10.6,'l'),(3.25,8.0,'s'),(4.35,8.2),(4.85,9.6,'s'),(HIT,9.0),(6.0,6.5),(7.85,5.55,'l'),(8.45,6.6,'s'),(10.84,9.8,'s')]
fv=[(0,46),(.4,56),(1.72,54),(SL,50),(HIT,50),(6.1,62),(7.85,58),(8.45,50),(10.84,40)]
rl=[(0,-24),(.4,5,'o'),(1.0,-4),(1.72,6),(SL,-3),(3.0,5),(4.0,-2),(HIT,-3),(6.1,4),(7.8,2.5),(8.45,-2),(10.84,0)]
def tgt(t):
    a=ch(t)
    if t<1.70: return a+V3((0,0,.15))
    if t<SL: return a.lerp(GR,smooth((t-1.70)/(SL-1.70)))
    return pw([(SL,GR),(3.0,GR+V3((.15,.15,.2))),(4.45,GR+V3((.25,.25,.35))),(4.88,GR+V3((.3,.3,1.0)),'s'),(HIT,GR+V3((.5,.5,.35)),'i'),(HIT+.55,PT,'s'),(7.80,PT+V3((-.15,-.15,.1)),'l'),(8.40,LC,'s'),(10.84,LC+V3((0,0,.05)))],t)
rng=np.random.default_rng(4); ph=rng.uniform(0,6.28,(6,4))
def hand(t,i): return sum(math.sin(t*w+ph[i,k])*a for k,(w,a) in enumerate(((1.7,.5),(3.1,.3),(5.3,.14),(9.1,.05))))
def shake(t):
    v=0
    for t0,a,dc in((SL,1.0,.16),(3.08,.28,.09),(3.83,.28,.09),(4.42,.28,.09),(HIT,.8,.15)):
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
s.frame_start=0; s.frame_end=int(D*FPS); fastcycles()
bpy.ops.wm.save_as_mainfile(filepath=R0+'bl/fight.blend'); print('SAVED',len(bpy.data.objects))
