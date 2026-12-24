import re
p='b/vfx.py'; t=open(p).read()
# hollow, torn energy shell instead of a solid ball
a=t.index("        core=M('SUBTRACT',1,lw"); b=t.index("    m=newmat('ball',bd)")
t=t[:a]+"""        fc=lw.outputs['Facing']; e=M('ADD',M('MULTIPLY',fc,.85),M('MULTIPLY',nz.outputs[0],1.5)); a=M('MULTIPLY',M('SUBTRACT',e,M('SUBTRACT',1.78,M('MULTIPLY',fd,.72))),2.6,clamp=True)
        return ramp(M('MULTIPLY',M('ADD',M('MULTIPLY',e,.62),-.15),M('ADD',M('MULTIPLY',fd,.7),.3),clamp=True),cols),M('MULTIPLY',M('ADD',M('MULTIPLY',fd,.7),.3),strength*.42),M('MULTIPLY',a,M('MINIMUM',M('MULTIPLY',fd,2.5),.9))
"""+t[b:]
t=t.replace("nz.inputs['Scale'].default_value=2.6; nz.inputs['Detail']","nz.inputs['Scale'].default_value=1.9; nz.inputs['Distortion'].default_value=1.2; nz.inputs['Detail']")
# thinner, streaky slash
t=t.replace("mp.inputs['Scale'].default_value=(3,16,1)","mp.inputs['Scale'].default_value=(2,26,1)").replace("M('MULTIPLY',e,M('ADD',nz.outputs[0],.35))","M('MULTIPLY',e,M('MULTIPLY',M('SUBTRACT',nz.outputs[0],.22),1.9))").replace("tail=.12,n=60,scale=1.3,wid=1.0","tail=.12,n=60,scale=1.3,wid=.62").replace("e=M('POWER',sp.outputs[1],1.6)","e=M('POWER',sp.outputs[1],2.2)")
t+='''
def petals(c,t0,dur,n,L,cols=GOLD,strength=7,seed=1,up=.5,w=.16,axis=None):
    """energy spikes bursting out of the impact"""
    rng=random.Random(seed)
    def bd(N,K,M,val,ramp):
        tc=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs[0],sp.inputs[0]); fd=val('fade',1); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5
        h=M('SUBTRACT',1,sp.outputs[1]); a=M('MULTIPLY',M('MULTIPLY',M('POWER',h,.7),M('SUBTRACT',1.05,lw.outputs['Facing'])),M('MULTIPLY',fd,1.3),clamp=True)
        return ramp(M('MULTIPLY',M('ADD',M('MULTIPLY',h,.75),.2),M('ADD',M('MULTIPLY',fd,.6),.4),clamp=True),cols),strength,a
    m=newmat('petal',bd); vkey(m,'fade',[(t0,1),(t0+dur*.4,.8),(t0+dur,0)])
    k=8;V=[];uv=[];F=[]
    for r in range(5):
        z=r/4; q=(1-z)**.8*(.35+1.3*z*(1-z)*2+.3)
        for j in range(k): a=2*math.pi*j/k; V.append((q*math.cos(a),q*math.sin(a)*.5,z)); uv.append((j/k,z))
    for r in range(4):
        for j in range(k): F.append((r*k+j,r*k+(j+1)%k,(r+1)*k+(j+1)%k,(r+1)*k+j))
    base=mesh('petal',V,F,uv,m); me=base.data; bpy.data.objects.remove(base)
    for p in me.polygons: p.use_smooth=True
    for i in range(n):
        a=2*math.pi*(i+rng.uniform(-.4,.4))/n; d=Vector((math.cos(a),math.sin(a),rng.uniform(.05,1)*up)).normalized()
        if axis: d=(Vector(axis).normalized()*.9+d*.9).normalized()
        o=bpy.data.objects.new('petal',me); bpy.context.scene.collection.objects.link(o); o.visible_shadow=False; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')@Quaternion((0,0,1),rng.uniform(0,3)); l=L*rng.uniform(.45,1); ww=w*rng.uniform(.6,1.4)
        for x in range(6):
            u=x/5; e=1-(1-u)**3; o.location=Vector(c)+d*l*.75*e; o.scale=(ww*(1-u*.75),ww*(1-u*.75),l*(.25+.75*math.sin(min(1,u*1.6)*math.pi/2))*(1-u*.35))
            o.keyframe_insert('location',frame=(t0+dur*u)*FPS); o.keyframe_insert('scale',frame=(t0+dur*u)*FPS)
        lin(o); show(o,t0,t0+dur)
'''
open(p,'w').write(t)
p='b/sky.py'; t=open(p).read()
t=t.replace("def strike(x,y,ang,L,wd,dep=0):\n    n=int(L/14)","def strike(x,y,ang,L,wd,dep=0):\n    n=int(L/11)").replace("ang+=rng.normal(0,.33); ang=ang*.93+(np.pi/2)*.07; x+=np.cos(ang)*14; y+=np.sin(ang)*14","ang+=rng.normal(0,.16); ang=ang*.94+(np.pi/2)*.06; j=ang+rng.choice([-1,1])*rng.uniform(.25,1.05); q=rng.uniform(7,17); x+=np.cos(j)*q; y+=np.sin(j)*q").replace("e0+.22); strike(x,y,np.pi/2+rng.normal(0,.3),430*s+90,4*s)","e0+.5); strike(x,y,np.pi/2+rng.normal(0,.25),700,4.2*s**.5)")
open(p,'w').write(t)
p='b/fight.py'; t=open(p).read()
R=[("yawL=[(0,face-40),(1.72,face+10),(SL,face),(11,face)]","yawL=[(0,8),(1.70,58),(SL-.06,face,'s'),(11,face)]"),
("ball(C0+V3((0,0,.4)),SL,.52,2.9,GOLD,9); ball(C0+V3((0,0,.5)),SL,.24,1.7,[(0,(1,.5,.1)),(1,(1,.95,.8))],18)","ball(C0+V3((0,0,.4)),SL,.60,3.1,GOLD,9,sq=.8); ball(C0+V3((0,0,.4)),SL,.40,2.0,GOLD,14); ball(C0+V3((0,0,.4)),SL,.12,.8,[(0,(1,.5,.1)),(1,(1,.95,.8))],14); petals(C0+V3((0,0,.1)),SL,.50,22,4.2,GOLD,7,up=.9)"),
("c=L0+V3(p); ball(c,t,.16,.75,GOLD,14)","c=L0+V3(p); ball(c,t,.20,.8,GOLD,12); petals(c,t,.20,9,1.5,GOLD,8,seed=int(t*7),up=1.0,w=.07)"),
("ball(HP,HIT,.34,1.9,W,14)","ball(HP,HIT,.36,1.7,W,12); petals(HP,HIT,.42,26,3.6,W,9,seed=5,up=1.6,w=.10,axis=(1,1,.3))"),
("cracks(C0,SL,D,3.6,GOLD,6)","cracks(C0,SL,HIT+.3,2.9,GOLD,4.5,hold=.7)"),("cracks(L0+V3((1.5,1.5,0)),HIT,D,2.2,GOLD,6,seed=11)","cracks(L0+V3((1.1,1.0,0)),HIT,D,2.3,GOLD,4.2,seed=11,hold=.8)"),
("120,0,D,CYAN,5,'emc',r=(.012,.045)","90,0,D,CYAN,2.2,'emc',r=(.007,.022)"),("80,SL,D,GOLD,7,'emg',r=(.010,.035)","70,SL,D,GOLD,3.5,'emg',r=(.006,.018)"),
("(-2.0,-6.2,.05),(0,0,45),1.25","(-3.7,-7.4,.05),(0,0,28),1.15"),("(HIT,1),(HIT+.9,.25),(D,.25)]","(HIT,1),(HIT+.6,0),(D,0)]"),
("(-4.6,-.1,1.35),(90,0,45),1.55","(-3.3,.1,.62),(90,0,45),1.02"),
("GR=L0+V3((.9,.9,1.0)); PT=V3((-2.7,-2.7,2.1))","GR=L0+V3((.9,.9,1.0)); PT=V3((-1.75,-1.75,2.0))"),
("az=[(0,-168),(.38,-152,'o'),(1.72,-62,'s')","az=[(0,-122),(.38,-104,'o'),(1.72,-30,'s')"),
("di=[(0,1.35),(.40,9.6,'O'),(1.72,8.4)","di=[(0,1.5),(.40,7.6,'O'),(1.72,6.6)"),("(HIT,8.6),(6.1,8.0),(7.85,7.2,'l'),(8.45,6.4)","(HIT,8.6),(6.0,5.9),(7.85,5.2,'l'),(8.45,5.6)"),
("PIN=V3((-1.55,-1.55,1.7))","PIN=V3((-1.75,-1.75,1.25))"),
("(HIT+.3,(18,0),'l'),(HIT+1.0,(34,6),'o'),(7.9,(42,9),'l')","(HIT+.3,(-14,0),'l'),(HIT+1.0,(-24,8),'o'),(7.9,(-30,12),'l')"),
("(HIT,.94),(HIT+.3,1.05),(7.8,1.10),(8.3,1.3)","(HIT,.80),(HIT+.3,.90),(7.8,.96),(8.3,1.3)"),
("show(G,1.86,SL+.44)","show(G,1.86,SL+.44)\nshow_=[(o.keyframe_insert('hide_render',frame=0),setattr(o,'hide_render',True),o.keyframe_insert('hide_render',frame=5.0*FPS)) for o in sn.mesh]"),
("(0,.9),(1.7,1.6),(SL-.03,2.2)","(0,3.0),(1.7,3.4),(SL-.03,2.6)"),
("gpos('fire',[(0,L0+V3((.6,.6,5.2))),(1.8,L0+V3((.6,.6,5.0)))","gpos('fire',[(0,L0+V3((.6,-2.0,4.0))),(1.0,L0+V3((1.4,-1.8,4.0))),(1.75,L0+V3((2.0,-1.2,4.2)))"),
("GOLD),M('MULTIPLY',fd,5),M('MULTIPLY',fd,M('ADD',M('MULTIPLY',lw.outputs['Facing'],.8),.35),clamp=True)","GOLD),M('MULTIPLY',fd,3.2),M('MULTIPLY',fd,M('ADD',M('MULTIPLY',lw.outputs['Facing'],.7),.18),clamp=True)")]
for a,b in R:
    assert a in t,a[:50]; t=t.replace(a,b)
open(p,'w').write(t)
