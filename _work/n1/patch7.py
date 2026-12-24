def ap(p,R):
    t=open(p).read()
    for a,b in R:
        if a not in t: print('MISS',p,a[:80]); continue
        t=t.replace(a,b,1)
    open(p,'w').write(t)
ap('b/lib.py',[("        if s.weapoff:\n            M=s.fk(P)","""        for side,fn in getattr(s,'arms',{}).items():   # lift / swing an arm in the chest's own frame: fn(t)->(raise deg, forward deg)
            up,fo=fn(t)
            if abs(up)+abs(fo)<.01: continue
            M=s.fk(P); b=f'Bip001 {side} UpperArm'; hr,hl=M['Bip001 R UpperArm'].translation,M['Bip001 L UpperArm'].translation
            sd=(hr-hl).normalized()*(1 if side=='R' else -1); u=M['Bip001 Neck'].translation-M['Bip001 Spine'].translation; u=(u-sd*u.dot(sd)).normalized(); ax=sd.cross(u)
            hd=M[b].translation.copy(); d=(M[f'Bip001 {side} Hand'].translation-hd).normalized(); R=Quaternion(ax,math.radians(up))
            if (R@d).dot(sd)<d.dot(sd): R=Quaternion(ax,-math.radians(up))
            fw=ax if side=='R' else -ax; F=Quaternion(u,math.radians(fo)); 
            if (F@sd).dot(getattr(s,'fwd',lambda M:fw)(M))<0: F=Quaternion(u,-math.radians(fo))
            N=Matrix.Translation(hd)@(F@R).to_matrix().to_4x4()@Matrix.Translation(-hd)@M[b]; bb=s.arm.data.bones[b]
            P[b]=(bb.matrix_local.inverted()@bb.parent.matrix_local@M[bb.parent.name].inverted()@N).decompose()
        if s.weapoff:
            M=s.fk(P)""")])
ap('b/fight.py',[("mt.bake(tlM,0,D,posM,yawM,tiltM)","""def arm_(k):
    def f(t):
        a=pw([(0,14),(SL,14),(2.45,50,'o'),(2.70,30),(2.92,92),(3.10,84),(3.40,22),(3.52,24),(3.70,94),(3.87,86),(4.08,24),(4.14,26),(4.30,96),(4.46,88),(4.80,18),(HIT,26),(HIT+.14,70,'o'),(HIT+1.0,58),(7.9,66),(8.5,30),(D,30)],t)
        q=pw([(2.70,0),(2.92,-28),(3.10,38,'l'),(3.40,0),(3.52,0),(3.70,-28),(3.87,38,'l'),(4.08,0),(4.14,0),(4.30,-28),(4.46,38,'l'),(4.80,0)],t)
        return (a*(1 if k else .86),q)
    return f
mt.arms={'R':arm_(1),'L':arm_(0)}
mt.bake(tlM,0,D,posM,yawM,tiltM)"""),
("((2.84,3.12),(3.66,3.88)","((2.94,3.12),(3.66,3.88)"),
("for t,p in((3.08,(1.3,1.3,1.55)),(3.83,(1.35,1.35,1.45)),(4.42,(1.35,1.35,1.6))):\n    c=L0+V3(p);","for t in(3.08,3.83,4.42):\n    c=hip(lp,tlL,posL,t).lerp(hip(mt,tlM,posM,t),.56); c.z=1.5;"),
("(-2.66,.54,.95),(90,0,45),.80","(-3.0,.20,1.05),(90,0,45),.74")])
