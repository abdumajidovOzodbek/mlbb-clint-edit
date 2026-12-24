p='b/fight.py'; t=open(p).read()
def r(a,b):
    global t
    if t.count(a)!=1: print('MISS',t.count(a),a[:90]); return
    t=t.replace(a,b)
# hero: rises, second leap, blade lands exactly on the cut (T=10.84)
r("(HIT,.35),(5.5,.50),(8.75,.86),(10.0,1.18),(10.9,1.26)],.20)]","(HIT,.35),(5.5,.50),(8.15,.74),(8.80,1.08),(9.3,1.24)],.20),\n     (9.08,'skill3',[(9.08,.0),(9.36,.10),(9.47,.13),(9.68,.30),(10.12,.60),(10.44,.72),(10.80,.95),(11,.97)],.24)]\nLO2,TD2,YH=9.46,10.80,150")
r("(SL-.06,face,'s'),(11,face)]\n#","(SL-.06,face,'s'),(8.9,face),(9.40,YH,'s'),(11,YH)]\n#")
r("posL=[(f/60,leap(f/60),'l') for f","""T9=9.04; o9=hipo(T9); HA2=V3(pw(posL0,T9))+o9; HB2=V3((-3.95,-3.35,hipo(TD2).z)); z2=hipo(LO2).z; ZT2=4.3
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
posL=[(f/60,leap(f/60),'l') for f""")
r("(8.3,1.3),(8.7,1.55)],.14)]","(8.3,1.3),(8.7,1.55),(11,1.55)],.14),\n     (8.98,'verigo',[(8.98,0),(12,3)],.42,True),(9.50,'run',[(9.50,0),(12,2.5)],.26,True)]\nC2=V3((-3.15,-2.0,0)); yto=lambda a,b: math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))+90")
r("(8.5,V3((-2.3,-1.0,.0)),'i')]","(8.5,V3((-2.3,-1.0,.0)),'i'),(8.98,V3((-1.5,.15,0)),'s'),(9.55,V3((-1.35,.35,0))),(10.80,V3((-2.15,-.75,0)),'l')]")
r("yawM=[(0,face+180),(D,face+180)]","yawM=[(0,face+180),(8.98,face+180),(9.5,325),(D,325)]")
r("(7.9,(-30,12),'l'),(8.5,(10,0))]","(7.9,(-30,12),'l'),(8.5,(10,0)),(9.2,(0,0))]")
r("(8.5,30),(D,30)],t)","(8.5,30),(9.4,24),(9.9,62),(D,96)],t)")
# suns: get back up and rush him
r("def mk_sun(i,S0,bd_,yaw,lag,far,idle):","def mk_sun(i,S0,bd_,yaw,lag,far,idle,goal,rs):")
r("(s0+FL+.5,1.45),(D,1.5)],.12)]","(s0+FL+.5,1.45),(D,1.5)],.12),(rs,'verigo',[(rs,.2),(rs+3,3.2)],.46,True),(rs+.56,'run',[(rs+.56,idle),(rs+4,idle+3.44)],.26,True)]\n    Lp=S0+bd_*(far+.5); goal=V3(goal); yr=yto(Lp,C2); yr=yaw+((yr-yaw+180)%360-180)")
r("        x=min(1,(t-s0)/FL); y=min(1,max(0,(t-s0-FL)/.45)); return S0+","        if t>rs+.5: return Lp.lerp(goal,min(1,((t-rs-.5)/(TD2-rs-.5)))**1.25)\n        x=min(1,(t-s0)/FL); y=min(1,max(0,(t-s0-FL)/.45)); return S0+")
r("[(0,yaw),(D,yaw)],[(0,(0,0)),(s0","[(0,yaw),(rs,yaw),(rs+.5,yr),(D,yr)],[(0,(0,0)),(s0")
r("34,.00,2.1,.0)","34,.00,2.1,.0,(-4.9,-1.15,0),8.86)"); r("95,.04,1.9,.7)","95,.04,1.9,.7,(-5.75,-2.55,0),8.72)"); r("-20,.08,1.6,1.3)","-20,.08,1.6,1.3,(-3.75,-.25,0),8.94)\n# Gord glides in for the last clash (he is the third kill)\ngd=Hero('gord','gord'); gd.root.scale=(SC*1.6,)*3; hero_mats(gd,gain=1.6); gd.bscale={'Dummy002':lambda t:.001,'Dummy003':lambda t:.001}\nG0,G1=V3((4.2,.9,0)),V3((-1.15,-2.35,0)); gd.bake([(0,'fight_idle',[(0,0),(1.9,1.9)],0,True),(9.4,'run',[(9.4,0),(12,2.6)],.2,True),(10.2,'skill1',[(10.2,.1),(11.2,1.1)],.25)],0,D,[(0,G0),(9.30,G0),(10.65,G1,'o'),(D,G1)],[(0,yto(G0,C2)),(D,yto(G0,C2)-20)])")
# vfx of the last leap
r("lin(G); vkey(gm,'fade',[(1.86,0),(1.95,1),(SL+.12,1),(SL+.42,0)]); show(G,1.86,SL+.44)","""lin(G); vkey(gm,'fade',[(1.86,0),(1.95,1),(SL+.12,1),(SL+.42,0),(10.56,0),(10.64,1),(11,1)]); show(G,1.86,SL+.44)
G2=bpy.data.objects.new('gblade2',gb); s.collection.objects.link(G2); G2.visible_shadow=False; G2.location=HB2*1; G2.location.z=.5; G2.rotation_mode='QUATERNION'; G2.scale=(3.0,)*3
for t,a in((10.56,-35),(10.80,84),(D,86)): G2.rotation_quaternion=Quaternion((0,0,1),math.radians(YH-90))@Quaternion((0,1,0),math.radians(a)); G2.keyframe_insert('rotation_quaternion',frame=t*FPS)
lin(G2); show(G2,10.56,D+1)
shock(V3((HA2.x,HA2.y,0)),LO2,.45,.3,2.6,GOLD,3.5,seed=14); rocks(V3((HA2.x,HA2.y,0)),LO2,14,4.6,.9,rk,seed=15); sparks(V3((HA2.x,HA2.y,.2)),LO2,30,6,.45,seed=33)
ball(C2+V3((0,0,.5)),10.79,.30,4.6,GOLD,6); ball(C2+V3((0,0,.5)),10.79,.20,2.6,[(0,(1,.5,.1)),(1,(1,.95,.8))],12); shock(C2,10.79,.5,.6,7,GOLD,7,seed=16)
TL(P1,10.52,10.80,tail=.22,strength=8)""")
r("(9.6,1.4),(10.2,2.2),(10.7,4.6),(D,5.2)]","(9.6,1.4),(10.5,1.8),(10.78,2.6),(10.82,7),(D,8)]")
r("(6.2,L0+V3((1.6,1.6,1.0))),(D,L0+V3((1.6,1.6,.7)))]","(6.2,L0+V3((1.6,1.6,1.0))),(9.5,L0+V3((1.6,1.6,1.0))),(10.7,C2+V3((0,0,1.6))),(D,C2+V3((0,0,1.4)))]")
r("(9.4,.25),(10.2,.45),(10.75,1.0),(D,1.0)]","(9.4,.25),(10.2,.2),(10.75,.3),(D,.6)]")
# camera
r("(8.45,-6,'s'),(10.84,-84,'l')]","(8.45,-14,'s'),(9.46,-44,'l'),(10.84,-84,'s')]")
r("(8.45,8,'s'),(10.84,48,'s')]","(8.45,9,'s'),(9.46,13),(10.15,14),(10.80,50,'s'),(D,50)]")
r("(8.45,6.6,'s'),(10.84,9.8,'s')]","(8.45,7.0,'s'),(9.46,9.0),(10.15,10.6),(10.84,10.8)]")
r("(8.45,50),(10.84,40)]","(8.45,50),(D,50)]")
r("    return pw([(SL,GR),(3.0","    if t>8.6:\n        w=smooth((t-8.6)/.8); q=V3((LC.x,LC.y,LC.z)).lerp(V3((-3.7,-2.5,.95)),smooth((t-8.6)/1.8)); return q+V3((0,0,w*.52*max(0,a.z-1.35)))\n    return pw([(SL,GR),(3.0")
r("(HIT,.8,.15)):","(HIT,.8,.15),(LO2,.25,.08),(10.80,.8,.15)):")
open(p,'w').write(t)
