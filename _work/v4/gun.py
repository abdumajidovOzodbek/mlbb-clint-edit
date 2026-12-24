import bpy,math,random,sys
from mathutils import Vector,Matrix,Euler
D=bpy.data; C=bpy.context; pi=math.pi
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.max_bounces=6; s.cycles.glossy_bounces=4; s.cycles.transmission_bounces=4; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False; s.cycles.sample_clamp_indirect=6
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - High Contrast'; s.render.use_persistent_data=True; s.render.fps=60
    w=D.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.008,.02,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
    return s
def mat(n,col,rough,metal=1,emit=None,es=0,bump=0,scale=60,coat=0,aniso=0,scratch=0):
    m=D.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Anisotropic'].default_value=aniso
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=es
    if bump or scratch:
        tc=t.nodes.new('ShaderNodeTexCoord'); n1=t.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=scale; n1.inputs['Detail'].default_value=6; mp=t.nodes.new('ShaderNodeMapping'); t.links.new(tc.outputs['Object'],mp.inputs[0]); mp.inputs['Scale'].default_value=(1,.12,1) if scratch else (1,1,1); t.links.new(mp.outputs[0],n1.inputs['Vector'])
        r=t.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value=max(.03,rough-.05); r.inputs[4].default_value=rough+.08; r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; t.links.new(n1.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Roughness'])
        if bump: bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02; t.links.new(n1.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
    return m
def obj(name,me,m=None,parent=None):
    o=D.objects.new(name,me); C.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    if parent: o.parent=parent
    return o
def smooth(o,ang=35):
    for p in o.data.polygons: p.use_smooth=True
    md=o.modifiers.new('ws','WEIGHTED_NORMAL') if 0 else None
    with C.temp_override(object=o,active_object=o,selected_objects=[o],selected_editable_objects=[o]): bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
def cyl(r,d,loc=(0,0,0),axis='Y',v=96,m=None,name='c',r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,vertices=v,location=loc,rotation=(pi/2,0,0) if axis=='Y' else (0,pi/2,0) if axis=='X' else (0,0,0))
    else: bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=d,vertices=v,location=loc,rotation=(pi/2,0,0))
    o=C.object; o.name=name; bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    if m: o.data.materials.append(m)
    return o
def box(sx,sy,sz,loc,m=None,bev=.05,name='b',seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=C.object; o.name=name; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if m: o.data.materials.append(m)
    if bev: b=o.modifiers.new('bv','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'
    return o
def cut(o,tools,op='DIFFERENCE'):
    bpy.ops.object.select_all(action='DESELECT')
    for t in tools: t.select_set(True)
    C.view_layer.objects.active=tools[0]
    if len(tools)>1: bpy.ops.object.join()
    t=C.object; md=o.modifiers.new('bo','BOOLEAN'); md.object=t; md.operation=op; md.solver='MANIFOLD'
    C.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    for q in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=q.name)
    D.objects.remove(t,do_unlink=True); return o
def bevel(o,w=.02,s=3): b=o.modifiers.new('bv','BEVEL'); b.width=w; b.segments=s; b.limit_method='ANGLE'; b.angle_limit=math.radians(40); b.harden_normals=False; smooth(o); return o
def lathe(prof,m=None,name='l',n=72):        # prof: (r,y) list, axis Y
    V=[];F=[]
    for r,y in prof:
        for i in range(n): a=2*pi*i/n; V.append((r*math.cos(a),y,r*math.sin(a)))
    for j in range(len(prof)-1):
        for i in range(n): F.append((j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n))
    me=D.meshes.new(name); me.from_pydata(V,[],F); me.validate(); o=obj(name,me,m)
    C.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    smooth(o,40); return o
def join(os,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os: o.select_set(True)
    C.view_layer.objects.active=os[0]; bpy.ops.object.join(); C.object.name=name; return C.object
class M: pass
def mats():
    M.steel=mat('steel',(.20,.205,.235),.25,1,scratch=1,scale=34); M.dark=mat('dark',(.075,.075,.095),.30,1,scratch=1,scale=40); M.chrome=mat('chrome',(.55,.56,.6),.13,1,scratch=1,scale=30)
    M.gold=mat('gold',(.95,.50,.13),.17,1,scratch=1,scale=26); M.brass=mat('brass',(.86,.50,.15),.17,1,scratch=1,scale=24); M.copper=mat('copper',(.85,.29,.11),.15,1,scratch=1,scale=24); M.nick=mat('nick',(.62,.58,.5),.2,1)
    M.ember=mat('ember',(1,.2,.03),.4,0,(1,.075,.008),1.15); M.goldp=mat('goldp',(1.0,.50,.11),.21,1); M.wood=mat('wood',(.16,.030,.018),.35,0,bump=.25,scale=18,coat=.6)
RC=.62
def cartridge(name='cart'):                    # base at y=0, tip towards -y
    c=lathe([(0,.0),(.10,0),(.115,-.012),(.13,0),(.27,0),(.288,-.02),(.288,-.065),(.242,-.085),(.242,-.12),(.249,-.15),(.249,-1.16),(.24,-1.2),(.232,-1.2)],M.brass,name)
    p=lathe([(0,.004),(.095,.004),(.105,-.01)],M.nick,name+'p'); b=lathe([(.234,-1.15),(.232,-1.32),(.219,-1.45),(.19,-1.58),(.15,-1.69),(.09,-1.76),(.03,-1.785),(0,-1.787)],M.copper,name+'b'); return join([c,p,b],name)
def cylinder():
    o=cyl(1.0,1.9,m=M.steel,name='cylinder',v=128); b=o.modifiers.new('b','BEVEL'); b.width=.05; b.segments=4; b.limit_method='ANGLE'
    T=[cyl(.252,2.4,(RC*math.sin(i*pi/3),0,RC*math.cos(i*pi/3)),v=64) for i in range(6)]+[cyl(.296,.16,(RC*math.sin(i*pi/3),.95,RC*math.cos(i*pi/3)),v=64) for i in range(6)]
    for q in T: cut(o,[q])
    for i in range(6):
        a=(i+.5)*pi/3; f=cyl(.24,1.3,(1.10*math.sin(a),-.55,1.10*math.cos(a)),v=48); bpy.ops.mesh.primitive_uv_sphere_add(radius=.24,location=(1.10*math.sin(a),.1,1.10*math.cos(a)),segments=48,ring_count=24); s=C.object; cut(o,[f]); cut(o,[s])
    for r,w,y in((1.01,.018,.62),(1.01,.018,.74)): bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=w,location=(0,y,0),rotation=(pi/2,0,0),major_segments=128); cut(o,[C.object])
    bevel(o,.012,2)
    g=[]
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0,minor_radius=.022,location=(0,.68,0),rotation=(pi/2,0,0),major_segments=128); t=C.object; t.data.materials.append(M.gold); smooth(t); g.append(t)
    r=cyl(.19,.12,(0,.99,0),v=6,m=M.gold); bevel(r,.02); g.append(r); r=cyl(.075,.2,(0,1.02,0),v=48,m=M.dark); bevel(r,.015); g.append(r)
    for i in range(6):
        a=(i+.5)*pi/3; q=box(.05,.05,.13,(.25*math.sin(a),.965,.25*math.cos(a)),M.gold,.012); q.rotation_euler=(0,a,0); g.append(q)
        bpy.ops.mesh.primitive_torus_add(major_radius=.300,minor_radius=.010,location=(RC*math.sin(i*pi/3),.952,RC*math.cos(i*pi/3)),rotation=(pi/2,0,0),major_segments=64); t=C.object; t.data.materials.append(M.gold); smooth(t); g.append(t)
    e=D.objects.new('cylE',None); C.scene.collection.objects.link(e)
    for q in [o]+g: q.parent=e
    return e
def light(loc,to,size,power,col,sy=None,name='L'):
    l=D.lights.new(name,'AREA'); l.energy=power; l.color=col; l.size=size; l.shape='RECTANGLE'; l.size_y=sy or size; o=D.objects.new(name,l); C.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def camera(lens=50,f=2.8):
    c=D.cameras.new('cam'); c.lens=lens; c.dof.use_dof=True; c.dof.aperture_fstop=f; c.clip_end=500; o=D.objects.new('cam',c); C.scene.collection.objects.link(o); C.scene.camera=o; return o
def aim(cam,loc,to,roll=0,focus=None):
    loc,to=Vector(loc),Vector(to); q=(to-loc).to_track_quat('-Z','Y'); cam.location=loc; cam.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); cam.data.dof.focus_distance=focus or (to-loc).length
def text(t,size,font,ex=.18,bev=.02,m=None,m2=None,space=1.0):
    f=D.fonts.load(font); c=D.curves.new('txt','FONT'); c.body=t; c.font=f; c.size=size; c.extrude=ex; c.bevel_depth=bev; c.bevel_resolution=3; c.align_x='CENTER'; c.align_y='CENTER'; c.space_character=space; o=D.objects.new('txt',c); C.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C.view_layer.objects.active=o; bpy.ops.object.convert(target='MESH'); o=C.object; o.data.materials.clear(); o.data.materials.append(m)
    if m2:
        o.data.materials.append(m2)
        for p in o.data.polygons: p.material_index=0 if abs(p.normal.z)>.98 else 1
    return o
def out(s,path,w,h,sp): s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.cycles.samples=sp; s.cycles.adaptive_threshold=.03; s.render.filepath=path; s.render.image_settings.file_format='PNG'

def studio(st=1.0):            # soft gradient environment so metal always has something to reflect
    t=C.scene.world.node_tree; bg=t.nodes['Background']; tc=t.nodes.new('ShaderNodeTexCoord'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'],sx.inputs[0])
    r=t.nodes.new('ShaderNodeValToRGB'); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1; t.links.new(sx.outputs['X'],mr.inputs[0]); t.links.new(mr.outputs[0],r.inputs[0])
    e=r.color_ramp.elements; e[0].position=0; e[0].color=(.55,.16,.03,1); e[1].position=1; e[1].color=(.12,.03,.42,1); q=r.color_ramp.elements.new(.5); q.color=(.02,.012,.03,1)
    lp=t.nodes.new('ShaderNodeLightPath'); mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; t.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); t.links.new(r.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.0035,.002,.006,1); t.links.new(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=st
def gun():                     # hand cannon, bore along -Y at z=RC, cylinder centre at the origin
    G=D.objects.new('gun',None); C.scene.collection.objects.link(G); P=[]
    b=cyl(.40,4.4,(0,-3.35,RC),v=8,m=M.steel); b.rotation_euler=(0,pi/8,0); bpy.ops.object.transform_apply(rotation=True); cut(b,[cyl(.235,5.0,(0,-3.4,RC),v=64)]); cut(b,[cyl(.30,.12,(0,-5.55,RC),v=64)]); bevel(b,.03); P.append(b)
    for k in range(6):          # rifling lands inside the bore
        a=k*pi/3; q=box(.05,4.2,.03,(.222*math.sin(a),-3.4,RC+.222*math.cos(a)),M.chrome,0); q.rotation_euler=(0,a,0); P.append(q)
    bpy.ops.mesh.primitive_torus_add(major_radius=.268,minor_radius=.022,location=(0,-5.52,RC),rotation=(pi/2,0,0),major_segments=96); t=C.object; t.data.materials.append(M.gold); smooth(t); P.append(t)
    l=box(.42,3.5,.52,(0,-2.95,RC-.60),M.dark,.07); P.append(l); l=box(.30,.06,.36,(0,-4.72,RC-.60),M.gold,.02); P.append(l)
    rb=box(.22,4.0,.20,(0,-3.25,RC+.46),M.dark,.03)
    for k in range(6): cut(rb,[box(.5,.36,.10,(0,-1.75-k*.55,RC+.46),None,0)])
    bevel(rb,.012); P.append(rb)
    sg=box(.09,.55,.34,(0,-5.1,RC+.68),M.ember,.03); P.append(sg)
    for sx in(-1,1):
        P.append(box(.03,2.6,.07,(sx*.385,-3.1,RC),M.ember,.01)); P.append(box(.05,2.9,.05,(sx*.225,-2.9,RC-.42),M.gold,.012))
    P.append(box(.55,2.9,.26,(0,.0,1.25),M.steel,.07)); P.append(box(.6,2.9,.3,(0,.05,-1.24),M.steel,.08)); P.append(box(.62,.5,2.6,(0,-1.28,-.05),M.steel,.09)); P.append(box(1.5,.55,2.5,(0,1.32,-.02),M.steel,.3))
    P.append(box(.62,1.0,1.1,(0,1.9,.35),M.steel,.2)); h=box(.26,.35,.95,(0,2.15,1.25),M.chrome,.08); hs=box(.34,.5,.16,(0,2.40,1.70),M.gold,.05); 
    hp=D.objects.new('ham',None); C.scene.collection.objects.link(hp); hp.location=(0,2.2,.85); hp.parent=G
    for q in(h,hs): q.location=Vector(q.location)-Vector((0,2.2,.85)); q.parent=hp
    g=box(.62,1.05,2.7,(0,2.55,-1.75),M.wood,.26); g.rotation_euler=(.42,0,0); P.append(g); g=box(.70,.25,.25,(0,3.05,-2.95),M.gold,.08); g.rotation_euler=(.42,0,0); P.append(g)
    bpy.ops.mesh.primitive_torus_add(major_radius=.62,minor_radius=.075,location=(0,.75,-1.85),rotation=(0,pi/2,0),major_segments=72); t=C.object; t.data.materials.append(M.steel); smooth(t); P.append(t)
    q=box(.14,.14,.62,(0,.85,-1.72),M.gold,.05); q.rotation_euler=(-.35,0,0); P.append(q)
    for q in P: q.parent=G
    return G,hp
def key(o,f,loc=None,rot=None,sc=None):
    if loc is not None: o.location=loc; o.keyframe_insert('location',frame=f)
    if rot is not None: o.rotation_euler=rot; o.keyframe_insert('rotation_euler',frame=f)
    if sc is not None: o.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc; o.keyframe_insert('scale',frame=f)
def linear():
    for a in D.actions:
        for l in a.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation='LINEAR'
