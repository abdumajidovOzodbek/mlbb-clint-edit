p='b/lib.py'; t=open(p).read()
t=t.replace("        if s.weapoff:\n            M=s.fk(P)","        for b,fn in getattr(s,'bscale',{}).items(): l,q,sc=P[b]; k=fn(t); P[b]=(l,q,sc*k)\n        if s.weapoff:\n            M=s.fk(P)")
open(p,'w').write(t)
p='b/vfx.py'; t=open(p).read()
a=t.index("    for i in range(n+1):\n        t=t0+(t1-t0)*i/n; M=h.fk"); b=t.index("    F=[(i*5+k,i*5+k+1,i*5+k+6,i*5+k+5) for i in range(n)")
t=t[:a]+"""    A=[];B=[]
    for i in range(n+1):
        t=t0+(t1-t0)*i/n; M=h.fk(h.pose(tl,t)); R=Matrix.Translation(Vector(pw(pos,t)))@Matrix.Rotation(math.radians(pw(yaw,t)),4,'Z')@Matrix.Scale(scale,4)
        W=R@arm.matrix_basis@M[bone]; A.append(W@(tip*1.02)); B.append(W@(base+(tip-base)*(1-wid)))
    def sm(X,sg=3.2):  # round off the straight pieces between animation keys
        X=np.array(X); r=int(sg*3); k=np.exp(-.5*(np.arange(-r,r+1)/sg)**2); k/=k.sum(); Y=np.concatenate([2*X[:1]-X[r:0:-1],X,2*X[-1:]-X[-2:-r-2:-1]]); return np.stack([np.convolve(Y[:,j],k,'valid') for j in range(3)],1)
    A=sm(A);B=sm(B)
    for i in range(n+1):
        for k in range(5): V.append(Vector(B[i]).lerp(Vector(A[i]),k/4)); uv.append((i/n,k/4))
"""+t[b:]
open(p,'w').write(t)
p='b/fight.py'; t=open(p).read()
R=[("tlL=[(0,'skill3'","lp.bscale={'Bip001 Prop1':lambda t: 1.0+.42*smooth((t-1.80)/.22)}\ntlL=[(0,'skill3'"),
("P1,P2='Bip001 Prop1','Bip001 Prop2'","P1,P2='Bip001 Prop1','Bip001 Prop2'\nfor o in lp.mesh:\n    if o.name.startswith('Object002'):\n        for f,hd in((-1,False),(int(SL*FPS)-1,False),(int(SL*FPS),True)): o.hide_render=hd; o.keyframe_insert('hide_render',frame=f)"),
("    TL(P1,a,b,tail=.16,strength=8); TL(P2,a,b,tail=.16,strength=8)","    TL(P1,a,b,tail=.17,strength=6)"),
("shock(HP,HIT,.42,.3,4.2,W,8,z=0,thick=.3,normal=(1,1,.15))","shock(HP,HIT,.42,.3,4.2,W,6,z=0,thick=.3,normal=(1,-.15,.35))"),
("petals(HP,HIT,.42,26,3.6,W,9,seed=5,up=1.6,w=.10","petals(HP,HIT,.42,26,3.4,W,5,seed=5,up=1.6,w=.055"),
("CYAN,4,z=0,thick=.3,normal=(1,1,.1),seed=4","CYAN,3,z=0,thick=.25,normal=(1,-.1,.2),seed=4"),
("PT=V3((-1.75,-1.75,2.0))","PT=V3((-1.35,-1.35,2.35))"),("PIN=V3((-1.75,-1.75,1.25))","PIN=V3((-1.40,-1.40,1.75))"),
("(6.0,5.9),(7.85,5.2,'l')","(6.0,5.2),(7.85,4.6,'l')"),("(6.0,2.5,'s'),(7.85,4.0,'l')","(6.0,-14,'s'),(7.85,-11,'l')"),
("(-3.3,.1,.62),(90,0,45),1.02","(-2.9,.5,.62),(90,0,45),1.0"),
("IMP=V3((-1.5,-1.5,2.4))","IMP=V3((-1.0,-1.0,2.9))")]
for a,b in R:
    assert a in t,a[:60]; t=t.replace(a,b)
open(p,'w').write(t)
