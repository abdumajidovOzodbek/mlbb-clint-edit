p='b/fight.py'; t=open(p).read()
a=t.index("# ---- Sun"); b=t.index("# ---------------- VFX"); t=t[:a]+"""# ---- Sun and his two doubles (three on screen at 8.7 s of the clip): all are blown off their feet and stay on the floor
FL=.60
def mk_sun(i,S0,bd_,yaw,lag,far,idle):
    S0=V3(S0); bd_=V3(bd_).normalized(); h=Hero('sun','sun%d'%i); h.root.scale=(SC,)*3; hero_mats(h,gain=1.25); s0=SL+lag
    tl=[(0,'fight_idle',[(0,idle),(3,idle+3)],0,True),(s0,'dead',[(s0,.25),(s0+.30,.62),(s0+FL,1.0),(s0+FL+.5,1.45),(D,1.5)],.12)]
    def sp(t):
        if t<=s0: return S0
        x=min(1,(t-s0)/FL); y=min(1,max(0,(t-s0-FL)/.45)); return S0+bd_*(far*x+.5*(1-(1-y)**2))+V3((0,0,4*1.05*x*(1-x)))
    h.bake(tl,0,D,[(f/60,sp(f/60),'l') for f in range(-2,int(D*60)+4)],[(0,yaw),(D,yaw)],[(0,(0,0)),(s0,(0,0)),(s0+.22,(-16,0)),(s0+FL,(0,0)),(D,(0,0))]); return h
sn=mk_sun(1,(-5.55,-2.35,0),(-.56,.83,0),34,.00,2.1,.0)
sn2=mk_sun(2,(-7.0,-3.9,0),(-1,.12,0),95,.04,1.9,.7)
sn3=mk_sun(3,(-3.1,-1.1,0),(.30,.95,0),-20,.08,1.6,1.3)
"""+t[b:]
open(p,'w').write(t)
p='b/pose.py'; t=open(p).read()
k="    put('gord','dead'"; assert k in t
t=t.replace(k,"    put('sun','dead',[(0,1.4),(D,1.5)],P+V3((3.3,1.7,0)),25,gain=1.25)\n    put('sun','dead',[(0,1.35),(D,1.5)],P+V3((-3.4,.6,0)),150,gain=1.25)\n"+k,1)
open(p,'w').write(t)
