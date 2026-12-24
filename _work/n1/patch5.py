import re
def ap(p,R):
    t=open(p).read()
    for a,b in R:
        if a not in t: print('MISS',p,a[:80]); continue
        t=t.replace(a,b,1)
    open(p,'w').write(t)
# --- lib: chained blends + light smoothing of the baked motion
ap('b/lib.py',[('''        P=one(tl[i])
        if i>0 and tl[i][3]>0 and t<tl[i][0]+tl[i][3]:
            a=smooth((t-tl[i][0])/tl[i][3]); Q=one(tl[i-1]); ''','''        P=one(tl[i])
        if i>0 and tl[i][3]>0 and t<tl[i][0]+tl[i][3]:
            a=smooth((t-tl[i][0])/tl[i][3]); Q=s.raw(tl[:i],t) '''),
("    def pose(s,tl,t):","    def pose(s,tl,t): return s.raw(tl,t,True)\n    def raw(s,tl,t,final=False):"),
("        for b,fn in getattr(s,'bscale',{}).items()","        if not final: return P\n        for b,fn in getattr(s,'bscale',{}).items()"),
("        act=bpy.data.actions.new(s.tag+'_bake')","""        if n>12:
            sg=1.15; kr=np.exp(-.5*(np.arange(-4,5)/sg)**2); kr/=kr.sum()
            def sm(X): Y=np.concatenate([X[:1]]*4+[X]+[X[-1:]]*4); return sum(w*Y[i:i+n] for i,w in enumerate(kr))
            L=sm(L); Qs=sm(Qs); Qs/=np.linalg.norm(Qs,axis=2,keepdims=True)
        act=bpy.data.actions.new(s.tag+'_bake')""")])
# --- vfx: never let a glowing particle float past the lens
t=open('b/vfx.py').read()
if 'def cull_embers' not in t: t+='''
def cull_embers(cm,T,near=3.4):
    s=bpy.context.scene; E=[o for o in s.objects if o.name.startswith('emb')]; bad=set()
    for f in range(0,int(T*FPS),4):
        s.frame_set(f); c=cm.matrix_world.translation.copy()
        for o in E:
            if o not in bad and (o.matrix_world.translation-c).length<near: bad.add(o)
    for o in bad: bpy.data.objects.remove(o)
    print('embers removed',len(bad),'of',len(E))
'''
open('b/vfx.py','w').write(t)
# --- fight
p='b/fight.py'; t=open(p).read()
a=t.index("tlL=[(0,'skill3'"); b=t.index("posL=["); t=t[:a]+"""tlL=[(0,'skill3',[(0,.40),(1.2,.60),(1.72,.72),(SL-.03,.95),(2.40,1.04),(3.2,1.75)],0),
     (2.52,'skill2_1',[(2.52,.0),(2.72,.08),(3.08,.38),(3.9,1.15)],.30),
     (3.44,'attack1_1',[(3.44,.0),(3.58,.03),(3.83,.26),(4.6,.95)],.24),
     (4.05,'attack2_1',[(4.05,.0),(4.17,.03),(4.42,.27),(5.2,.95)],.24),
     (4.58,'attack4_1',[(4.58,.0),(4.72,.03),(HIT,.35),(5.5,.50),(8.75,.86),(10.0,1.18),(10.9,1.26)],.20)]
"""+t[b:]
a=t.index("tlM=[(0,'fight_idle'"); b=t.index("PIN=V3("); t=t[:a]+"""tlM=[(0,'fight_idle',[(0,.2),(2,1.6),(3,1.95)],0),(SL+.02,'verigo',[(SL,.0),(2.9,.75)],.14),
     (2.60,'attack3',[(2.60,.0),(2.76,.03),(3.08,.31),(4.0,1.2)],.28),(3.46,'attack1',[(3.46,.0),(3.58,.03),(3.83,.27),(4.6,1.0)],.26),
     (4.06,'attack2',[(4.06,.0),(4.16,.03),(4.42,.30),(5.2,1.0)],.26),(4.56,'verigo',[(4.56,.0),(5.3,.6)],.28),(HIT+.03,'dead',[(HIT,.80),(HIT+.3,.90),(7.8,.96),(8.3,1.3),(8.7,1.55)],.14)]
"""+t[b:]
a=t.index("posM=[(0,M0)"); b=t.index("yawM=["); t=t[:a]+"""G_=lambda k:M0+V3((k,k,0))
posM=[(0,G_(0)),(SL,G_(0)),(2.45,G_(.75),'o'),(2.62,G_(.75)),(3.05,G_(.05)),(3.08,G_(.05)),(3.42,G_(.62),'o'),(3.54,G_(.62)),(3.81,G_(.12)),(3.83,G_(.12)),(4.12,G_(.60),'o'),(4.18,G_(.60)),(4.40,G_(.18)),(4.42,G_(.18)),(4.78,G_(.50),'o'),(HIT+.045,G_(.50)),
      (HIT+.28,V3((-2.3,-2.3,1.25)),'l'),(HIT+1.0,PIN,'o'),(7.9,PIN+V3((.10,.10,.16)),'l'),(8.5,V3((-2.3,-1.0,.0)),'i')]
# keep the two bodies apart: measure hip distance on every frame and push Martis back smoothly where they would overlap
def hip(h,tl,pos,t):
    p=h.arm.matrix_basis@h.fk(h.raw(tl,t))['Bip001 Pelvis'].translation*1.0; return pw(pos,t)+Matrix.Rotation(math.radians(face if h is lp else face+180),4,'Z').to_3x3()@(p*SC)
u_=V3((1,1,0)).normalized(); ts=[2.4+i/30 for i in range(int((HIT-2.4)*30)+1)]
gap=np.array([(hip(mt,tlM,posM,t)-hip(lp,tlL,posL,t)).dot(u_) for t in ts]); need=np.clip(1.62-gap,0,None); print('min gap before',round(gap.min(),2))
need=np.array([need[max(0,i-3):i+4].max() for i in range(len(need))]); kr=np.exp(-.5*(np.arange(-6,7)/2.4)**2); kr/=kr.sum(); need=np.convolve(np.pad(need,6,'edge'),kr,'valid')
pm0=list(posM); push=lambda t: float(np.interp(t,[2.2]+ts+[HIT+.28],[0]+list(need)+[0]))
posM=[(f/60,V3(pw(pm0,f/60))+u_*push(f/60),'l') for f in range(-2,int(D*60)+4)]
print('min gap after',round(min((hip(mt,tlM,posM,t)-hip(lp,tlL,posL,t)).dot(u_) for t in ts),2))
"""+t[b:]
a=t.index("# ---- Sun"); b=t.index("# ---------------- VFX"); t=t[:a]+"""# ---- Sun: stands beside Martis, is blown off his feet by the slam, lands behind and stays on the floor
S0=V3((-5.55,-2.35,0)); sn=Hero('sun'); sn.root.scale=(SC,)*3; hero_mats(sn,gain=1.25); bd_=V3((-.56,.83,0)); FL=.60
tlS=[(0,'fight_idle',[(0,0),(2.03,2.03)],0),(SL,'dead',[(SL,.25),(SL+.30,.62),(SL+FL,1.0),(SL+FL+.5,1.45),(D,1.5)],.12)]
def sp(t):
    if t<=SL: return S0
    x=min(1,(t-SL)/FL); y=min(1,max(0,(t-SL-FL)/.45)); return S0+bd_*(2.1*x+.55*(1-(1-y)**2))+V3((0,0,4*1.05*x*(1-x)))
posS=[(f/60,sp(f/60),'l') for f in range(-2,int(D*60)+4)]
sn.bake(tlS,0,D,posS,[(0,34),(D,34)],[(0,(0,0)),(SL,(0,0)),(SL+.22,(-16,0)),(SL+FL,(0,0)),(D,(0,0))])
"""+t[b:]
t=re.sub(r"\nshow_=\[.*","",t)
for x,y in [("((2.78,3.10),(3.55,3.86),(4.18,4.44),(4.86,HIT+.02))","((2.84,3.12),(3.66,3.88),(4.24,4.46),(4.88,HIT+.02))"),("((2.84,3.08),(3.56,3.82),(4.18,4.40))","((2.95,3.10),(3.70,3.85),(4.29,4.44))"),
 ("(SL,-66),(2.50,-80,'l')","(SL,-50),(2.50,-58,'l')"),("s.frame_start=0;","cull_embers(cm,D); s.frame_start=0;")]:
    if x not in t: print('MISS',x)
    t=t.replace(x,y)
t=t.replace("mt.bake(tlM,0,D,posM,yawM,tiltM)","mt.bake(tlM,0,D,posM,yawM,tiltM)")
open(p,'w').write(t)
ap('b/pose.py',[("s.frame_start=0;","cull_embers(cm,D,3.2); s.frame_start=0;")])
