import bpy,math,random
import numpy as np
from mathutils import Matrix,Vector,Quaternion,Euler
R0='/tmp/claude-0/s/865274369941/scratchpad/n1/'
FPS=60
def smooth(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def pw(keys,t):
    """piecewise value; keys [(t,v[,ease])] ease: 'l' linear 's' smooth(default) 'o' out 'i' in"""
    if t<=keys[0][0]: return keys[0][1]
    for a,b in zip(keys,keys[1:]):
        if t<=b[0]:
            x=(t-a[0])/max(1e-9,b[0]-a[0]); e=b[2] if len(b)>2 else 's'
            x={'l':lambda x:x,'s':smooth,'o':lambda x:1-(1-x)**3,'i':lambda x:x**3,'O':lambda x:1-(1-x)**5}[e](x)
            va,vb=a[1],b[1]
            if isinstance(va,(tuple,list,Vector)): return Vector([p+(q-p)*x for p,q in zip(va,vb)])
            return va+(vb-va)*x
    return keys[-1][1]
# ---------- characters
WEAP={'martis':[('Bone034','Bip001 R Hand'),('Bone035b','Bip001 L Hand')],'sun':[('Bip001 Prop1','Bip001 R Hand')]}
class Hero:
    def __init__(s,name,tag=None):
        s.n=name; s.tag=tag or name
        with bpy.data.libraries.load(R0+f'bl/{name}.blend') as (f,t):
            t.objects=[o for o in f.objects if not o.startswith('Ico')]; t.actions=f.actions
        s.obs=[o for o in t.objects if o]; s.acts={a.name.split('.')[0]:a for a in t.actions}
        s.arm=[o for o in s.obs if o.type=='ARMATURE'][0]; s.mesh=[o for o in s.obs if o.type=='MESH']
        for o in list(s.obs):
            if name=='martis' and o.name.startswith('Plane'): s.mesh.remove(o); s.obs.remove(o); bpy.data.objects.remove(o); continue
            bpy.context.scene.collection.objects.link(o)
        s.root=bpy.data.objects.new(s.tag+'_root',None); bpy.context.scene.collection.objects.link(s.root)
        if s.arm.animation_data:
            for t in list(s.arm.animation_data.nla_tracks): s.arm.animation_data.nla_tracks.remove(t)
        if name=='gord':
            k=2.15/0.0404; s.arm.parent=s.root; s.arm.scale=[x*k for x in s.arm.scale]
        else: s.arm.parent=s.root
        s.src=24.0; s.f0=1 if name=='gord' else 0
        s.bones=[b for b in s.arm.data.bones]; s.bn=[b.name for b in s.bones]
        # bones with no keys rest where the original file puts them, not at the bind pose
        s.cache={}; s.dflt={}
        if name!='gord':
            from gltf import G,q2m
            g=G(R0+f'mdl/{name}.glb'); N={x.get('name',''):x for x in g.N}
            for b in s.bones:
                x=N.get(b.name)
                if not x: print('no node',b.name); continue
                r=x.get('rotation',[0,0,0,1]); L_=Matrix.LocRotScale(Vector(x.get('translation',[0,0,0])),Quaternion((r[3],r[0],r[1],r[2])),Vector(x.get('scale',[1,1,1])))
                if b.parent is None:  # bones hanging outside the skeleton root
                    W=g.world('city_idle',0)[b.name]; L_=s.arm.matrix_basis.inverted()@Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))@Matrix([list(r_) for r_ in W])
                R_=(b.parent.matrix_local.inverted()@b.matrix_local) if b.parent else b.matrix_local
                s.dflt[b.name]=(R_.inverted()@L_).decompose()
        s.weapoff={}
        for w,h in WEAP.get(name,[]):
            FK=s.fk(s.sample('city_idle',.2)); s.weapoff[w]=(h,FK[h].inverted()@FK[w])
        for pb in s.arm.pose.bones: pb.rotation_mode='QUATERNION'
    def curves(s,act):
        if act in s.cache: return s.cache[act]
        a=s.acts[act]; sl=a.slots[0]; cb=a.layers[0].strips[0].channelbag(sl); D={}
        for fc in cb.fcurves:
            if not fc.data_path.startswith('pose.bones["'): continue
            b=fc.data_path.split('"')[1]; p=fc.data_path.rsplit('.',1)[1]
            n=len(fc.keyframe_points); co=np.empty(n*2); fc.keyframe_points.foreach_get('co',co); D[(b,p,fc.array_index)]=(co[::2],co[1::2])
        s.cache[act]=D; return D
    def dur(s,act):
        a=s.acts[act]; return (a.frame_range[1]-a.frame_range[0])/s.src
    def sample(s,act,sec):
        D=s.curves(act); f=sec*s.src+s.f0; P={}
        for b in s.bn:
            g=lambda p,i,d: (lambda k: float(np.interp(f,*k)) if k else d)(D.get((b,p,i)))
            q=None
            if (b,'rotation_quaternion',0) in D:
                xs=D[(b,'rotation_quaternion',0)][0]; k=int(np.clip(np.searchsorted(xs,f)-1,0,max(0,len(xs)-2))); 
                if len(xs)>1:
                    al=float(np.clip((f-xs[k])/(xs[k+1]-xs[k]),0,1))
                    qa=Quaternion([D[(b,'rotation_quaternion',i)][1][min(k,len(D[(b,'rotation_quaternion',i)][1])-1)] for i in range(4)]); qb=Quaternion([D[(b,'rotation_quaternion',i)][1][min(k+1,len(D[(b,'rotation_quaternion',i)][1])-1)] for i in range(4)])
                    if qa.dot(qb)<0: qb.negate()
                    q=qa.slerp(qb,al)
                else: q=Quaternion([D[(b,'rotation_quaternion',i)][1][0] for i in range(4)])
            elif (b,'rotation_euler',0) in D: q=Euler([g('rotation_euler',i,0) for i in range(3)]).to_quaternion()
            else: q=None
            dl,dq,ds=s.dflt.get(b,(Vector((0,0,0)),Quaternion(),Vector((1,1,1))))
            P[b]=(Vector([g('location',i,dl[i]) for i in range(3)]),dq.copy() if q is None else q,Vector([g('scale',i,ds[i]) for i in range(3)]))
        return P
    def fk(s,P):
        M={}
        for b in s.bones:
            l,q,sc=P[b.name]; B=Matrix.LocRotScale(l,q,sc)
            M[b.name]=(M[b.parent.name]@(b.parent.matrix_local.inverted()@b.matrix_local) if b.parent else b.matrix_local)@B
        return M
    def pose(s,tl,t): return s.raw(tl,t,True)
    def raw(s,tl,t,final=False):
        """tl: list of (t0,act,[(t,src sec),...],blend)"""
        i=0
        for k,c in enumerate(tl):
            if t>=c[0]: i=k
        def one(c):
            x=t if c is tl[i] else t
            m=c[2]; sec=float(np.interp(x,[p[0] for p in m],[p[1] for p in m]))
            if len(c)>4 and c[4]: sec=sec%s.dur(c[1])
            Q=s.sample(c[1],sec)
            return s.swap_props(Q) if c[1] in getattr(s,'swap',()) else Q
        P=one(tl[i])
        if i>0 and tl[i][3]>0 and t<tl[i][0]+tl[i][3]:
            a=smooth((t-tl[i][0])/tl[i][3]); Q=s.raw(tl[:i],t) 
            for b in P:
                qa,qb=Q[b][1],P[b][1].copy()
                if qa.dot(qb)<0: qb.negate()
                P[b]=(Q[b][0].lerp(P[b][0],a),qa.slerp(qb,a),Q[b][2].lerp(P[b][2],a))
        if not final: return P
        for b,fn in getattr(s,'bscale',{}).items(): l,q,sc=P[b]; k=fn(t); P[b]=(l,q,sc*k)
        for side,fn in getattr(s,'arms',{}).items():   # lift / swing an arm in the chest's own frame: fn(t)->(raise deg, forward deg)
            up,fo=fn(t)
            if abs(up)+abs(fo)<.01: continue
            M=s.fk(P); b=f'Bip001 {side} UpperArm'; hr,hl=M['Bip001 R UpperArm'].translation,M['Bip001 L UpperArm'].translation
            sd=(hr-hl).normalized()*(1 if side=='R' else -1); u=M['Bip001 Neck'].translation-M['Bip001 Spine'].translation; u=(u-sd*u.dot(sd)).normalized(); ax=sd.cross(u)
            hd=M[b].translation.copy(); d=(M[f'Bip001 {side} Hand'].translation-hd).normalized(); R=Quaternion(ax,math.radians(up))
            if (R@d).dot(sd)<d.dot(sd): R=Quaternion(ax,-math.radians(up))
            F=Quaternion(u,math.radians(fo if side=='R' else -fo))   # + = forward
            N=Matrix.Translation(hd)@(F@R).to_matrix().to_4x4()@Matrix.Translation(-hd)@M[b]; bb=s.arm.data.bones[b]
            P[b]=(bb.matrix_local.inverted()@bb.parent.matrix_local@M[bb.parent.name].inverted()@N).decompose()
        if s.weapoff:
            M=s.fk(P)
            for w,(h,o) in s.weapoff.items():
                l,q,sc=(s.arm.data.bones[w].matrix_local.inverted()@M[h]@o).decompose(); P[w]=(l,q,sc)
        if getattr(s,'flat',None):   # dropped weapons lie flat on the floor next to the hand
            M=s.fk(P); B=s.arm.matrix_basis
            for w,(c,mj,mn,th) in s.flat.items():
                W=B@M[w]; R=W.to_3x3(); u=(R@mj).normalized(); h=Vector((u.x,u.y,0)); h=h.normalized() if h.length>.05 else Vector((1,0,0)); q1=u.rotation_difference(h); n=q1@(R@mn).normalized()
                z=Vector((0,0,1 if n.z>=0 else -1)); n=(n-h*n.dot(h)).normalized(); ang=math.atan2(n.cross(z).dot(h),n.dot(z)); Q=(Quaternion(h,ang)@q1).to_matrix().to_4x4()
                p=W@c; N=Matrix.Translation(Vector((p.x,p.y,th)))@Q@Matrix.Translation(-p)@W; bb=s.arm.data.bones[w]
                P[w]=(bb.matrix_local.inverted()@B.inverted()@N).decompose()
        if getattr(s,'tips',None):   # a sword in the hand never goes into the floor: turn it in the grip until its tip is above
            M=s.fk(P); B=s.arm.matrix_basis
            for w,E in s.tips.items():
                W=B@M[w]; g=min(((B@M[f'Bip001 {q} Hand']).translation for q in 'RL'),key=lambda v:(v-W.translation).length); e=min((W@x for x in E),key=lambda v:v.z); r=(e-g).length; lo=getattr(s,'tiplow',.09)
                if e.z>=lo or r<.2: continue
                d=e-g; h=Vector((d.x,d.y,0)); h=h.normalized() if h.length>1e-3 else Vector((1,0,0)); a0=math.asin(max(-1,min(1,d.z/r))); a1=math.asin(max(-1,min(1,(lo-g.z)/r))); ax=h.cross(Vector((0,0,1)))
                N=Matrix.Translation(g)@Quaternion(ax,a1-a0).to_matrix().to_4x4()@Matrix.Translation(-g)@W; bb=s.arm.data.bones[w]; L=B.inverted()@N
                if bb.parent: L=bb.parent.matrix_local@M[bb.parent.name].inverted()@L
                P[w]=(bb.matrix_local.inverted()@L).decompose()
        return P
    def set_swap(s,acts,oa,ob,a='Bip001 Prop1',b='Bip001 Prop2'):
        """the two swords look the same: let them change places (hands) in these actions. T = rigid move from sword a's mesh to sword b's"""
        A,B=[np.array([(s.arm.matrix_world.inverted()@o.matrix_world@v.co)[:] for v in o.data.vertices]) for o in(oa,ob)]; ca,cb=A.mean(0),B.mean(0); u,_,vt=np.linalg.svd((A-ca).T@(B-cb)); R=vt.T@np.diag([1,1,np.sign(np.linalg.det(vt.T@u.T))])@u.T
        T=np.eye(4); T[:3,:3]=R; T[:3,3]=cb-R@ca; print('T swap fit error',float(np.abs((A-ca)@R.T+cb-B).max())); s.swap=acts; s.swT=(a,b,Matrix(T.tolist()))
    def swap_props(s,P):
        a,b,T=s.swT; bl=s.arm.data.bones; M=s.fk(P); P=dict(P)
        for w,o,X in((a,b,T),(b,a,T.inverted())):
            N=M[o]@bl[o].matrix_local.inverted()@X@bl[w].matrix_local; q=bl[w]; L=N if not q.parent else q.parent.matrix_local@M[q.parent.name].inverted()@N; P[w]=(q.matrix_local.inverted()@L).decompose()
        return P
    def lay_weapons(s,act,sec,names=None):
        """main axes of every weapon (as it looks in this pose) in the space of the bone that carries it"""
        s.flat={}; P=s.raw([(0,act,[(0,sec)],0)],0); M=s.fk(P); bl=s.arm.data.bones
        for w in names or s.weapoff:
            kids={w}|{b.name for b in bl[w].children_recursive}; V=[]; iw=M[w].inverted()
            for o in s.mesh:
                X=s.arm.matrix_world.inverted()@o.matrix_world; nm={g.index:g.name for g in o.vertex_groups}; T={n:iw@M[n]@bl[n].matrix_local.inverted()@X for n in kids}
                for v in o.data.vertices:
                    g=[(nm[k.group],k.weight) for k in v.groups if k.weight>.001]
                    if g and sum(x for n,x in g if n in kids)>.5*sum(x for _,x in g):
                        g=[(n,x) for n,x in g if n in kids]; q=sum(x for _,x in g); V.append(sum(((T[n]@v.co)*(x/q) for n,x in g),Vector((0,0,0)))[:])
            if len(V)<20: print('T no weapon',s.tag,w); continue
            A=np.array(V); c=(A.max(0)+A.min(0))/2; _,_,vt=np.linalg.svd(A-A.mean(0),full_matrices=False); R=np.array((s.arm.matrix_basis@M[w]).to_3x3()); k=np.linalg.norm(R@vt[2]); th=float(np.abs((A-c)@vt[2]).max()*k)
            q=(A-c)@vt[0]; s.ends=getattr(s,'ends',{}); s.ends[w]=[Vector(c+vt[0]*x) for x in(q.min(),q.max())]
            s.flat[w]=(Vector(c),Vector(vt[0]),Vector(vt[2]),th*.75+.01); print('T weapon',s.tag,w,len(V),'length',round(float(np.ptp(A@vt[0]))*k,2),'half thick',round(th,2))
    def bake(s,tl,T0,T1,pos,yaw,tilt=None,step=1):
        """pos: keys of Vector, yaw keys degrees, tilt keys (x,y) deg"""
        fr=list(range(int(T0*FPS)-2,int(T1*FPS)+4,step)); n=len(fr); s.fr=fr
        nb=len(s.bn); L=np.zeros((n,nb,3)); Qs=np.zeros((n,nb,4)); S=np.zeros((n,nb,3)); s.world=[]
        prev={}
        for k,f in enumerate(fr):
            P=s.pose(tl,f/FPS)
            for j,b in enumerate(s.bn):
                l,q,sc=P[b]
                if b in prev and prev[b].dot(q)<0: q=q.copy(); q.negate()
                prev[b]=q; L[k,j]=l; Qs[k,j]=q; S[k,j]=sc
        if n>12:
            sg=1.15; kr=np.exp(-.5*(np.arange(-4,5)/sg)**2); kr/=kr.sum()
            def sm(X): Y=np.concatenate([X[:1]]*4+[X]+[X[-1:]]*4); return sum(w*Y[i:i+n] for i,w in enumerate(kr))
            L=sm(L); Qs=sm(Qs); Qs/=np.linalg.norm(Qs,axis=2,keepdims=True)
        act=bpy.data.actions.new(s.tag+'_bake'); ad=s.arm.animation_data or s.arm.animation_data_create()
        sl=act.slots.new('OBJECT',s.arm.name); lay=act.layers.new('l'); st=lay.strips.new(type='KEYFRAME'); cb=st.channelbag(sl,ensure=True)
        ad.action=act; ad.action_slot=sl
        def put(cb,path,idx,vals):
            if np.ptp(vals)<1e-6: vals=vals[:1]; F=fr[:1]
            else: F=fr
            fc=cb.fcurves.new(path,index=idx); fc.keyframe_points.add(len(F)); co=np.empty(len(F)*2); co[::2]=F; co[1::2]=vals
            fc.keyframe_points.foreach_set('co',co); fc.keyframe_points.foreach_set('interpolation',[1]*len(F)); fc.update()
        for j,b in enumerate(s.bn):
            for i in range(3): put(cb,f'pose.bones["{b}"].location',i,L[:,j,i]); put(cb,f'pose.bones["{b}"].scale',i,S[:,j,i])
            for i in range(4): put(cb,f'pose.bones["{b}"].rotation_quaternion',i,Qs[:,j,i])
        r=s.root; r.rotation_mode='XYZ'
        for k,f in enumerate(fr):
            t=f/FPS; r.location=pw(pos,t); a=pw(tilt,t) if tilt else (0,0); r.rotation_euler=(math.radians(a[0]),math.radians(a[1]),math.radians(pw(yaw,t)))
            r.keyframe_insert('location',frame=f); r.keyframe_insert('rotation_euler',frame=f)
        lin(r)
def fcs(o):
    a=o.animation_data.action; return [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
def lin(o):
    for fc in fcs(o):
        for k in fc.keyframe_points: k.interpolation='LINEAR'
# ---------- materials
def hero_mat(m,rim=(.35,.6,1.0),rimk=.55,emit=.10,sat=1.12,bright=1.25):
    nt=m.node_tree; N=nt.nodes; K=nt.links; P=[n for n in N if n.type=='BSDF_PRINCIPLED']
    if not P: return
    p=P[0]; bc=p.inputs['Base Color']
    if not bc.is_linked: return
    src=bc.links[0].from_socket
    h=N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=bright; K.new(src,h.inputs['Color'])
    K.new(h.outputs[0],bc)
    for nm in('Metallic','Roughness','Emission Color','Specular IOR Level'):
        for l in list(p.inputs[nm].links): K.remove(l)
    p.inputs['Metallic'].default_value=.15; p.inputs['Roughness'].default_value=.42; p.inputs['Specular IOR Level'].default_value=.45
    # rim + a little self light, painted-texture look
    lw=N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.32
    pw_=N.new('ShaderNodeMath'); pw_.operation='POWER'; pw_.inputs[1].default_value=2.2; K.new(lw.outputs['Facing'],pw_.inputs[0])
    mul=N.new('ShaderNodeMath'); mul.operation='MULTIPLY'; mul.inputs[1].default_value=rimk; K.new(pw_.outputs[0],mul.inputs[0])
    e1=N.new('ShaderNodeVectorMath'); e1.operation='SCALE'; K.new(h.outputs[0],e1.inputs[0]); e1.inputs['Scale'].default_value=emit
    e2=N.new('ShaderNodeVectorMath'); e2.operation='SCALE'; e2.inputs[0].default_value=rim; K.new(mul.outputs[0],e2.inputs['Scale'])
    ad=N.new('ShaderNodeVectorMath'); ad.operation='ADD'; K.new(e1.outputs[0],ad.inputs[0]); K.new(e2.outputs[0],ad.inputs[1])
    K.new(ad.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1
def map_mats(tint=(.62,.86,1.25),bright=1.0):
    seen=set()
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        for m in o.data.materials:
            if not m or m.name in seen or not m.node_tree: continue
            seen.add(m.name); nt=m.node_tree; N=nt.nodes; K=nt.links; P=[n for n in N if n.type=='BSDF_PRINCIPLED']
            if not P: continue
            p=P[0]; bc=p.inputs['Base Color']
            for nm in('Metallic','Roughness','Emission Color','Specular IOR Level','Normal'):
                for l in list(p.inputs[nm].links): K.remove(l)
            p.inputs['Metallic'].default_value=0; p.inputs['Roughness'].default_value=.62; p.inputs['Specular IOR Level'].default_value=.35; p.inputs['Emission Strength'].default_value=0
            if not bc.is_linked: continue
            src=bc.links[0].from_socket
            mx=N.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY'; mx.inputs[1].default_value=[c*bright for c in tint]; K.new(src,mx.inputs[0]); K.new(mx.outputs[0],bc)
            leaf=any(k in m.name for k in('leaf','plant','zhiwu','grass'))
            if leaf: # hard alpha
                al=p.inputs['Alpha']
                if al.is_linked:
                    a=al.links[0].from_socket; g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.45; K.new(a,g.inputs[0]); K.new(g.outputs[0],al)
            else:
                for l in list(p.inputs['Alpha'].links): K.remove(l)
                p.inputs['Alpha'].default_value=1
def emis(name,col,strength=5,alpha=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links; N.clear()
    o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); t=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader')
    e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=strength; x.inputs[0].default_value=alpha
    K.new(t.outputs[0],x.inputs[1]); K.new(e.outputs[0],x.inputs[2]); K.new(x.outputs[0],o.inputs[0])
    return m,e,x
# ---------- world
def world(rot=0,strength=1.0,amb=.55,bolt=None):
    w=bpy.data.worlds.new('sky'); bpy.context.scene.world=w; w.use_nodes=True; N=w.node_tree.nodes; K=w.node_tree.links; N.clear()
    out=N.new('ShaderNodeOutputWorld'); tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Generated'],sp.inputs[0])
    def M(op,a,b=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if hasattr(v,'links') or hasattr(v,'is_output'): K.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[0]
    az=M('ARCTAN2',sp.outputs[1],sp.outputs[0]); u=M('FRACT',M('ADD',M('DIVIDE',az,2*math.pi),.5+rot))
    el=M('ARCSINE',sp.outputs[2]); v=M('DIVIDE',M('ADD',el,math.radians(10)),math.radians(90))
    cb=N.new('ShaderNodeCombineXYZ'); K.new(u,cb.inputs[0]); K.new(v,cb.inputs[1])
    def tex(p):
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(R0+p,check_existing=True); t.extension='EXTEND'; K.new(cb.outputs[0],t.inputs[0]); return t
    a=tex('tex/sky.hdr'); b=tex('tex/bolts.hdr')
    bk=N.new('ShaderNodeVectorMath'); bk.operation='SCALE'; K.new(b.outputs[0],bk.inputs[0]); bk.inputs['Scale'].default_value=1.0
    ad=N.new('ShaderNodeVectorMath'); ad.operation='ADD'; K.new(a.outputs[0],ad.inputs[0]); K.new(bk.outputs[0],ad.inputs[1])
    bg=N.new('ShaderNodeBackground'); K.new(ad.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=strength
    b2=N.new('ShaderNodeBackground'); b2.inputs[0].default_value=(.10,.17,.42,1); b2.inputs[1].default_value=amb
    lp=N.new('ShaderNodeLightPath'); mx=N.new('ShaderNodeMixShader'); K.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); K.new(b2.outputs[0],mx.inputs[1]); K.new(bg.outputs[0],mx.inputs[2]); K.new(mx.outputs[0],out.inputs[0])
    return bg,b2,bk
def light(kind,name,loc,col,e,size=1,target=None):
    l=bpy.data.lights.new(name,kind); o=bpy.data.objects.new(name,l); bpy.context.scene.collection.objects.link(o); o.location=loc; l.color=col; l.energy=e
    if kind=='SUN': l.angle=size
    elif kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    if target is not None: o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def cam():
    c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); s=bpy.context.scene; s.collection.objects.link(o); s.camera=o; c.sensor_width=36; c.clip_end=900; c.clip_start=.05; o.rotation_mode='QUATERNION'; return o
def look(o,loc,tgt,roll=0):
    q=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y'); o.location=loc; o.rotation_quaternion=q@Quaternion((0,0,1),math.radians(roll))
def setup(res=(1920,1080),spp=24,mb=True,den=True):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=False; c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=1; c.transmission_bounces=0; c.transparent_max_bounces=24
    c.use_denoising=den
    if den: c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'
    c.sample_clamp_indirect=3; c.caustics_reflective=False; c.caustics_refractive=False
    s.render.resolution_x,s.render.resolution_y=res; s.render.resolution_percentage=100; s.render.fps=FPS; s.render.use_motion_blur=mb; s.render.motion_blur_shutter=.6
    s.view_settings.view_transform='Standard'; s.render.use_persistent_data=True
    s.cycles.use_light_tree=True
