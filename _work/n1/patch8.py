p='b/fight.py'; t=open(p).read()
def r(a,b):
    global t
    if t.count(a)!=1: print('MISS',t.count(a),a[:80]); return
    t=t.replace(a,b)
r("[(0,.40),(1.2,.60),(1.72,.72),(SL-.03,.95),(2.40,1.04),(3.2,1.75)]","[(0,.0),(.28,.10),(.38,.13),(.62,.30),(1.25,.60),(1.62,.72),(SL-.03,.95),(2.40,1.04),(3.2,1.75)]")
i=t.index("posL=[(0,L0+V3((-.2"); j=t.index("lp.bake(tlL"); t=t[:i]+"""posL0=[(0,L0),(2.7,L0),(3.05,L0+V3((.35,.35,0))),(3.5,L0+V3((.2,.2,0))),(3.8,L0+V3((.55,.5,0))),(4.66,L0+V3((.7,.65,0))),(HIT,L0+V3((1.0,.95,0)))]
yawL=[(0,face-22),(.30,face-14),(SL-.06,face,'s'),(11,face)]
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
posL=[(f/60,leap(f/60),'l') for f in range(-2,int(D*60)+4)]
print('leap from',[round(x,2) for x in HA],'to',[round(x,2) for x in HB])
"""+t[j:]
r("(0,L0+V3((.6,-2.0,4.0))),(1.0,L0+V3((1.4,-1.8,4.0)))","(0,L0+V3((-1.2,-3.6,2.6))),(1.0,L0+V3((1.0,-2.4,4.6)))")
r("az=[(0,-122),(.38,-104,'o'),(1.72,-30,'s'),(SL,-50)","az=[(0,-12),(.36,-20,'l'),(1.45,-66,'s'),(SL,-50,'s')")
r("el=[(0,26),(.38,-6,'o'),(1.0,-13),(1.70,-12)","el=[(0,9),(.36,3),(1.15,-12,'s'),(1.62,-11)")
r("di=[(0,1.5),(.40,7.6,'O'),(1.72,6.6)","di=[(0,2.6),(.34,5.6,'O'),(1.0,7.4,'s'),(1.62,6.9)")
r("rl=[(0,-24),(.4,5,'o'),(1.0,-4),(1.72,6),(SL,-3)","rl=[(0,-8),(.36,3,'o'),(1.0,-3),(1.62,4),(SL,-3)")
r("fv=[(0,46),(.4,56),(1.72,54)","fv=[(0,46),(.4,52),(1.62,54)")
r("# slam\n","# push-off: dust ring, stones and a few sparks where he leaves the ground\nT0_=V3((HA.x,HA.y,0)); rk=bpy.data.materials.new('rock'); rk.use_nodes=True; rebuild(rk,None,None,flat=(.20,.22,.26),rim=.3,spec=.1)\nshock(T0_,LO,.45,.3,2.6,GOLD,3.5); rocks(T0_,LO,14,4.6,.9,rk,seed=12); sparks(T0_+V3((0,0,.2)),LO,30,6,.45,seed=31)\n# slam\n")
r("rk=bpy.data.materials.new('rock'); rk.use_nodes=True; rebuild(rk,None,None,flat=(.20,.22,.26),rim=.3,spec=.1); rocks(C0","rocks(C0")
open(p,'w').write(t)
