from mats import *
def newmat(name,build):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links; N.clear(); out=N.new('ShaderNodeOutputMaterial')
    def Mt(op,a,b=None,c=None,clamp=False):
        n=N.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: K.new(v,n.inputs[i])
        return n.outputs[0]
    def val(nm,v): n=N.new('ShaderNodeValue'); n.name=nm; n.outputs[0].default_value=v; return n.outputs[0]
    def ramp(f,stops):
        r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for x,(p,c) in zip(e,stops): x.position=p; x.color=(*c,1)
        K.new(f,r.inputs[0]); return r.outputs[0]
    col,strg,al=build(N,K,Mt,val,ramp)
    em=N.new('ShaderNodeEmission'); K.new(col,em.inputs[0]) if not isinstance(col,tuple) else setattr(em.inputs[0],'default_value',(*col,1))
    K.new(strg,em.inputs[1]) if not isinstance(strg,(int,float)) else setattr(em.inputs[1],'default_value',strg)
    t=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader'); K.new(al,x.inputs[0]) if not isinstance(al,(int,float)) else setattr(x.inputs[0],'default_value',al)
    K.new(t.outputs[0],x.inputs[1]); K.new(em.outputs[0],x.inputs[2]); K.new(x.outputs[0],out.inputs[0]); m.cycles.emission_sampling='NONE'; return m
def vkey(m,name,keys):
    s=m.node_tree.nodes[name].outputs[0]
    for t,v in keys: s.default_value=v; s.keyframe_insert('default_value',frame=t*FPS)
GOLD=[(0,(.55,.03,.0)),(.35,(1,.20,.02)),(.7,(1,.62,.14)),(1,(1,.95,.7))]
CYAN=[(0,(.0,.06,.45)),(.35,(.02,.35,1)),(.7,(.2,.85,1)),(1,(.9,1,1))]
RED=[(0,(.35,.0,.03)),(.35,(1,.05,.05)),(.7,(1,.35,.22)),(1,(1,.9,.8))]
def show(o,a,b):
    for f,h in((-1,True),(round(a*FPS),False),(round(b*FPS),True)): o.hide_render=h; o.hide_viewport=h; o.keyframe_insert('hide_render',frame=f); o.keyframe_insert('hide_viewport',frame=f)
def mesh(name,V,F,uv=None,mat=None):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); 
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); 
        for i,lp in enumerate(me.loops): l.data[i].uv=uv[lp.vertex_index]
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    o.visible_shadow=False; return o
def tips(h,ob,bone):
    arm=h.arm; b=arm.data.bones[bone]; inv=b.matrix_local.inverted(); o=[x for x in h.mesh if x.name.split('.')[0]==ob][0]
    P=[inv@(arm.matrix_world.inverted()@o.matrix_world@v.co) for v in o.data.vertices]
    P.sort(key=lambda p:p.length); return P[-1],P[-1]*.28
def trail(h,tl,pos,yaw,bone,tip,base,t0,t1,cols=GOLD,strength=7,life=.16,tail=.12,n=60,scale=1.3,wid=.62):
    V=[];uv=[]; arm=h.arm; 
    A=[];B=[]
    for i in range(n+1):
        t=t0+(t1-t0)*i/n; M=h.fk(h.pose(tl,t)); R=Matrix.Translation(Vector(pw(pos,t)))@Matrix.Rotation(math.radians(pw(yaw,t)),4,'Z')@Matrix.Scale(scale,4)
        W=R@arm.matrix_basis@M[bone]; A.append(W@(tip*1.02)); B.append(W@(base+(tip-base)*(1-wid)))
    def sm(X,sg=3.2):  # round off the straight pieces between animation keys
        X=np.array(X); r=int(sg*3); k=np.exp(-.5*(np.arange(-r,r+1)/sg)**2); k/=k.sum(); Y=np.concatenate([2*X[:1]-X[r:0:-1],X,2*X[-1:]-X[-2:-r-2:-1]]); return np.stack([np.convolve(Y[:,j],k,'valid') for j in range(3)],1)
    A=sm(A);B=sm(B)
    for i in range(n+1):
        for k in range(5): V.append(Vector(B[i]).lerp(Vector(A[i]),k/4)); uv.append((i/n,k/4))
    F=[(i*5+k,i*5+k+1,i*5+k+6,i*5+k+5) for i in range(n) for k in range(4)]
    def bd(N,K,M,val,ramp):
        tc=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs[0],sp.inputs[0]); now=val('now',0)
        age=M('SUBTRACT',now,sp.outputs[0]); vis=M('MULTIPLY',M('GREATER_THAN',age,0),M('SUBTRACT',1,M('DIVIDE',age,tail/(t1-t0) if t1>t0 else 1,clamp=True)))
        nz=N.new('ShaderNodeTexNoise'); mp=N.new('ShaderNodeMapping'); K.new(tc.outputs[0],mp.inputs[0]); mp.inputs['Scale'].default_value=(2,26,1); K.new(mp.outputs[0],nz.inputs[0]); nz.inputs['Detail'].default_value=3
        e=M('POWER',sp.outputs[1],2.2); a=M('MULTIPLY',vis,M('MULTIPLY',e,M('MULTIPLY',M('SUBTRACT',nz.outputs[0],.22),1.9)),clamp=True)
        return ramp(M('MULTIPLY',vis,M('ADD',M('MULTIPLY',e,.8),.25),clamp=True),cols),strength,a
    m=newmat('trail',bd); o=mesh('trail',V,F,uv,m); vkey(m,'now',[(t0,0),(t1,1),(t1+tail+.02,1+(tail+.02)/(t1-t0))]); 
    for fc in [f for l in m.node_tree.animation_data.action.layers for s in l.strips for cb in s.channelbags for f in cb.fcurves]:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
    show(o,t0,t1+tail+.03); return o
def shock(c,t0,dur,r0,r1,cols=GOLD,strength=6,z=.06,thick=.35,normal=None,seed=0):
    n=72; V=[];uv=[]
    for i in range(n):
        a=2*math.pi*i/n
        for k in range(5): r=1-thick+thick*k/4; V.append((r*math.cos(a),r*math.sin(a),0)); uv.append((i/n*9,k/4))
    F=[(i*5+k,i*5+k+1,((i+1)%n)*5+k+1,((i+1)%n)*5+k) for i in range(n) for k in range(4)]
    def bd(N,K,M,val,ramp):
        tc=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs[0],sp.inputs[0]); fd=val('fade',1); oc=N.new('ShaderNodeTexCoord')
        nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=5+seed; K.new(oc.outputs['Object'],nz.inputs[0]); nz.inputs['Detail'].default_value=4
        v=sp.outputs[1]; e=M('MULTIPLY',M('POWER',v,2.2),M('LESS_THAN',v,.985)); a=M('MULTIPLY',e,M('MULTIPLY',fd,M('MULTIPLY',nz.outputs[0],1.7)),clamp=True)
        return ramp(M('MULTIPLY',fd,M('ADD',M('MULTIPLY',e,.7),.3),clamp=True),cols),strength,a
    m=newmat('shock',bd); o=mesh('shock',V,F,uv,m); o.location=(c[0],c[1],c[2]+z)
    if normal: o.rotation_euler=Vector(normal).to_track_quat('Z','Y').to_euler()
    vkey(m,'fade',[(t0,1),(t0+dur*.35,.85),(t0+dur,0)])
    for x in range(9): u=x/8; r=r0+(r1-r0)*(1-(1-u)**3); o.scale=(r,r,r); o.keyframe_insert('scale',frame=(t0+dur*u)*FPS)
    lin(o); show(o,t0,t0+dur); return o
def ball(c,t0,dur,r,cols=GOLD,strength=12,sq=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,radius=1,location=c); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.visible_shadow=False
    def bd(N,K,M,val,ramp):
        lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; fd=val('fade',1); oc=N.new('ShaderNodeTexCoord'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.9; nz.inputs['Distortion'].default_value=1.2; nz.inputs['Detail'].default_value=5; nz.noise_dimensions='4D'; K.new(oc.outputs['Object'],nz.inputs[0]); K.new(M('MULTIPLY',fd,1.5),nz.inputs['W'])
        fc=lw.outputs['Facing']; e=M('ADD',M('MULTIPLY',fc,.85),M('MULTIPLY',nz.outputs[0],1.5)); a=M('MULTIPLY',M('SUBTRACT',e,M('SUBTRACT',1.78,M('MULTIPLY',fd,.72))),2.6,clamp=True)
        return ramp(M('MULTIPLY',M('ADD',M('MULTIPLY',e,.62),-.15),M('ADD',M('MULTIPLY',fd,.7),.3),clamp=True),cols),M('MULTIPLY',M('ADD',M('MULTIPLY',fd,.7),.3),strength*.42),M('MULTIPLY',a,M('MINIMUM',M('MULTIPLY',fd,2.5),.9))
    m=newmat('ball',bd); o.data.materials.append(m); vkey(m,'fade',[(t0,1),(t0+dur*.3,.9),(t0+dur,.0)])
    for x in range(9): u=x/8; q=r*(.25+.75*(1-(1-u)**3)); o.scale=(q,q,q*sq); o.keyframe_insert('scale',frame=(t0+dur*u)*FPS)
    lin(o); show(o,t0,t0+dur); return o
_sm={}
def smat(cols,strength,tag):
    if tag not in _sm:
        def bd(N,K,M,val,ramp):
            oi=N.new('ShaderNodeObjectInfo'); return ramp(M('MULTIPLY_ADD',oi.outputs['Random'],.5,.5),cols),strength,1.0
        _sm[tag]=newmat(tag,bd)
    return _sm[tag]
def sparks(c,t0,n,v0,life,cols=GOLD,strength=14,r=.022,seed=1,up=.6,g=9,axis=None,spread=1.0,tag='sp',slow=None,stretch=3.5):
    """ballistic streaks. slow: function real t -> effect time (for slow motion)"""
    rng=random.Random(seed); m=smat(cols,strength,tag); me=bpy.data.meshes.new('spk'); s=1
    V=[(0,0,-stretch),(s,0,0),(0,s,0),(-s,0,0),(0,-s,0),(0,0,stretch)]; F=[(0,2,1),(0,3,2),(0,4,3),(0,1,4),(5,1,2),(5,2,3),(5,3,4),(5,4,1)]; me.from_pydata(V,[],F); me.materials.append(m)
    f0=int(t0*FPS)
    for i in range(n):
        d=Vector((rng.gauss(0,1),rng.gauss(0,1),abs(rng.gauss(0,1))*up)).normalized()
        if axis: d=(Vector(axis).normalized()*1.0+d*spread).normalized()
        v=d*v0*rng.uniform(.25,1.0)**.8; L=life*rng.uniform(.45,1); rr=r*rng.uniform(.5,1.5); o=bpy.data.objects.new('spk',me); bpy.context.scene.collection.objects.link(o); o.visible_shadow=False; o.rotation_mode='QUATERNION'
        k=0; t=t0; last=None; T1=t0+(L if not slow else L*4)
        while t<=T1+1e-6:
            e=(t-t0) if not slow else slow(t)-slow(t0)
            u=min(1,e/L); dr=(1-math.exp(-2.4*e))/2.4; p=Vector(c)+v*dr+Vector((0,0,-.5*g*e*e)); vel=v*math.exp(-2.4*e)+Vector((0,0,-g*e))
            if p.z<.03: p.z=.03
            o.location=p; o.rotation_quaternion=vel.to_track_quat('Z','Y'); q=rr*(1-u)**.6+1e-4; o.scale=(q,q,q*(1+vel.length*.12)); 
            for a in('location','rotation_quaternion','scale'): o.keyframe_insert(a,frame=t*FPS)
            if u>=1: break
            t+=3/FPS
        lin(o); show(o,t0,t+1/FPS)
def rocks(c,t0,n,v0,life,mat,seed=2,slow=None):
    rng=random.Random(seed)
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); o=bpy.context.object
        for v in o.data.vertices: v.co*=rng.uniform(.6,1.25)
        o.data.materials.append(mat); sc=rng.uniform(.05,.17); a=rng.uniform(0,2*math.pi); d=Vector((math.cos(a),math.sin(a),rng.uniform(.8,2.2))).normalized(); v=d*v0*rng.uniform(.4,1); w=[rng.uniform(-9,9) for _ in range(3)]
        t=t0
        while t<=t0+life:
            e=t-t0 if not slow else slow(t)-slow(t0); p=Vector(c)+Vector((math.cos(a)*.6,math.sin(a)*.6,0))+v*e+Vector((0,0,-.5*11*e*e)); p.z=max(p.z,.04); o.location=p; o.rotation_euler=[x*e for x in w]; q=sc*min(1,(t0+life-t)/.25+.01); o.scale=(q,q*1.3,q*.9)
            for k in('location','rotation_euler','scale'): o.keyframe_insert(k,frame=t*FPS)
            t+=3/FPS
        lin(o); show(o,t0,t0+life)
def cracks(c,t0,t1,r,cols=GOLD,strength=7,rays=9,seed=3,z=.035,hold=1.0):
    """glowing jagged star cracks on the ground (electric star under the hero)"""
    rng=random.Random(seed); V=[];F=[];uv=[]
    def branch(p,a,L,w,dep,u0):
        n=max(3,int(L/.28)); prev=None
        for i in range(n+1):
            u=i/n; ww=w*(1-u)**.8+.004; nx,ny=-math.sin(a),math.cos(a); V.extend([(p[0]+nx*ww,p[1]+ny*ww,0),(p[0]-nx*ww,p[1]-ny*ww,0)]); q=u0+(1-u0)*u; uv.extend([(q,0),(q,1)])
            k=len(V)-4
            if prev is not None: F.append((k,k+1,k+3,k+2))
            prev=1
            if dep<2 and i>0 and rng.random()<.33: branch(p,a+rng.choice((-1,1))*rng.uniform(.5,1.0),L*(1-u)*.6,ww*.65,dep+1,q); prev=None; V.extend([(p[0]+nx*ww,p[1]+ny*ww,0),(p[0]-nx*ww,p[1]-ny*ww,0)]); uv.extend([(q,0),(q,1)]); prev=1
            a+=rng.gauss(0,.28); p=(p[0]+math.cos(a)*L/n,p[1]+math.sin(a)*L/n)
    for i in range(rays): branch((0,0),2*math.pi*i/rays+rng.uniform(-.2,.2),r*rng.uniform(.6,1),.10,0,0)
    # drop bad quads (between separate branches)
    F=[f for f in F if (Vector(V[f[0]])-Vector(V[f[2]])).length<.7]
    def bd(N,K,M,val,ramp):
        tc=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs[0],sp.inputs[0]); g=val('grow',0); fd=val('fade',1)
        a=M('MULTIPLY',M('LESS_THAN',sp.outputs[0],g),fd); return ramp(M('MULTIPLY',M('SUBTRACT',1.05,M('MULTIPLY',sp.outputs[0],.75)),M('ADD',M('MULTIPLY',fd,.6),.4),clamp=True),cols),M('MULTIPLY',fd,strength),a
    m=newmat('crack',bd); o=mesh('crack',V,F,uv,m); o.location=(c[0],c[1],z); vkey(m,'grow',[(t0,.02),(t0+.12,1.05)]); vkey(m,'fade',[(t0,1),(t0+.3,.9),(t1-.5,.55*hold),(t1,.45*hold)]); show(o,t0,t1); return o
def disc_glow(c,r,cols,keys,z=.03,strength=1.2):
    V=[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)]
    def bd(N,K,M,val,ramp):
        tc=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeVectorMath'); sp.operation='DISTANCE'; K.new(tc.outputs[0],sp.inputs[0]); sp.inputs[1].default_value=(.5,.5,0); d=M('MULTIPLY',sp.outputs['Value'],2); a=M('POWER',M('SUBTRACT',1,d,clamp=True),1.8); fd=val('fade',0)
        return ramp(a,cols),strength,M('MULTIPLY',M('MULTIPLY',a,fd),.8,clamp=True)
    m=newmat('dg',bd); o=mesh('dg',V,[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],m); o.scale=(r,r,1); o.location=(c[0],c[1],z); vkey(m,'fade',keys); return o
def embers(c,box,n,t0,t1,cols,strength,tag,r=(.012,.05),seed=5,vz=.5):
    rng=random.Random(seed); m=smat(cols,strength,tag); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); b=bpy.context.object; me=b.data; me.materials.append(m); bpy.data.objects.remove(b)
    for i in range(n):
        o=bpy.data.objects.new('emb',me); bpy.context.scene.collection.objects.link(o); o.visible_shadow=False; p=Vector([c[k]+rng.uniform(-1,1)*box[k] for k in range(3)]); v=Vector((rng.gauss(0,.25),rng.gauss(0,.25),rng.uniform(.2,1)*vz)); q=rng.uniform(*r)*(1 if rng.random()<.85 else 1.8); o.scale=(q,q,q)
        ph=rng.uniform(0,6)
        for j in range(8): t=t0+(t1-t0)*j/7; o.location=p+v*(t-t0)+Vector((math.sin(ph+t),math.cos(ph*1.3+t*.8),0))*.18; o.keyframe_insert('location',frame=t*FPS)
def text3d(s,loc,rot,size,cols,strength,font,extr=.03,tag='txt',keys=None):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=extr; c.align_x='CENTER'; c.align_y='CENTER'; c.font=bpy.data.fonts.load(R0+'font/'+font,check_existing=True); c.space_character=1.05; o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=[math.radians(x) for x in rot]; o.visible_shadow=False
    def bd(N,K,M,val,ramp):
        fd=val('fade',1); r=N.new('ShaderNodeRGB'); r.outputs[0].default_value=(*cols,1); return r.outputs[0],M('MULTIPLY',fd,strength),M('MINIMUM',fd,1)
    m=newmat(tag,bd); c.materials.append(m)
    if keys: vkey(m,'fade',keys)
    return o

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

def cull_embers(cm,T,near=3.4):
    s=bpy.context.scene; E=[o for o in s.objects if o.name.startswith('emb')]; bad=set()
    for f in range(0,int(T*FPS),4):
        s.frame_set(f); c=cm.matrix_world.translation.copy()
        for o in E:
            if o not in bad and (o.matrix_world.translation-c).length<near: bad.add(o)
    for o in bad: bpy.data.objects.remove(o)
    print('embers removed',len(bad),'of',len(E))
