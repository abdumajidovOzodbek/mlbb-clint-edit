# fast game-style shading: one real sun with shadows, all the rest computed in the shader (no bounces, no noise)
from lib import *
def amb_group():
    g=bpy.data.node_groups.get('AMB')
    if g: return g
    g=bpy.data.node_groups.new('AMB','ShaderNodeTree'); I=g.interface
    I.new_socket('Color',in_out='INPUT',socket_type='NodeSocketColor'); I.new_socket('Rim',in_out='INPUT',socket_type='NodeSocketFloat'); I.new_socket('Spec',in_out='INPUT',socket_type='NodeSocketFloat')
    I.new_socket('Out',in_out='OUTPUT',socket_type='NodeSocketColor')
    N=g.nodes; K=g.links; gi=N.new('NodeGroupInput'); go=N.new('NodeGroupOutput'); ge=N.new('ShaderNodeNewGeometry')
    def V(op,a,b=None,sc=None):
        n=N.new('ShaderNodeVectorMath'); n.operation=op
        for i,v in((0,a),(1,b)):
            if v is None: continue
            if isinstance(v,(tuple,list)): n.inputs[i].default_value=v
            else: K.new(v,n.inputs[i])
        if sc is not None:
            if isinstance(sc,(int,float)): n.inputs['Scale'].default_value=sc
            else: K.new(sc,n.inputs['Scale'])
        return n.outputs['Value'] if op in('DOT_PRODUCT','LENGTH') else n.outputs[0]
    def M(op,a,b=None,name=None,clamp=False):
        n=N.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        if name: n.name=name
        for i,v in((0,a),(1,b)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: K.new(v,n.inputs[i])
        return n.outputs[0]
    def val(name,v): n=N.new('ShaderNodeValue'); n.name=name; n.outputs[0].default_value=v; return n.outputs[0]
    nrm=ge.outputs['Normal']; pos=ge.outputs['Position']; inc=ge.outputs['Incoming']
    sp=N.new('ShaderNodeSeparateXYZ'); K.new(nrm,sp.inputs[0])
    up=M('MULTIPLY_ADD',sp.outputs[2],.5); up.node.inputs[2].default_value=.5
    sky=V('SCALE',(.16,.27,.62),sc=M('MULTIPLY',up,val('sky',.55)))
    fd=M('MAXIMUM',V('DOT_PRODUCT',nrm,(-.62,-.45,.35)),0); fill=V('SCALE',(.50,.22,.95),sc=M('MULTIPLY',fd,val('fill',.40)))
    tot=V('ADD',sky,fill)
    for tag,col in(('fire',(1.0,.42,.10)),('cy',(.10,.75,1.0))):
        cp=N.new('ShaderNodeCombineXYZ'); cp.name=tag+'_pos'
        d=V('SUBTRACT',cp.outputs[0],pos); L=V('LENGTH',d); dn=V('NORMALIZE',d)
        nl=M('MULTIPLY_ADD',V('DOT_PRODUCT',nrm,dn),.75); nl.node.inputs[2].default_value=.25; nl=M('MAXIMUM',nl,0)
        fall=M('DIVIDE',nl,M('ADD',M('MULTIPLY',M('MULTIPLY',L,L),.12),.35))
        tot=V('ADD',tot,V('SCALE',col,sc=M('MULTIPLY',fall,val(tag,0))))
    out=V('MULTIPLY',gi.outputs['Color'],tot)
    # rim from the storm behind + cheap highlight
    nv=M('ABSOLUTE',V('DOT_PRODUCT',nrm,inc)); rim=M('POWER',M('SUBTRACT',1,nv),3.0); rim=M('MULTIPLY',rim,M('MULTIPLY',gi.outputs['Rim'],up)); out=V('ADD',out,V('SCALE',(.38,.62,1.0),sc=rim))
    hv=V('NORMALIZE',V('ADD',inc,(.42,.50,.76))); sp2=M('POWER',M('MAXIMUM',V('DOT_PRODUCT',nrm,hv),0),36); out=V('ADD',out,V('SCALE',V('ADD',V('SCALE',gi.outputs['Color'],sc=1.6),(.15,.2,.3)),sc=M('MULTIPLY',sp2,gi.outputs['Spec'])))
    K.new(out,go.inputs[0]); return g
def rebuild(m,tex_socket=None,alpha=None,gain=1.0,tint=(1,1,1),sat=1.0,rim=.0,spec=.0,diff=1.0,flat=None):
    nt=m.node_tree; N=nt.nodes; K=nt.links
    out=[n for n in N if n.type=='OUTPUT_MATERIAL'][0]
    h=N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=gain
    if tex_socket: K.new(tex_socket,h.inputs['Color'])
    else: h.inputs['Color'].default_value=(*(flat or (.3,.35,.4)),1)
    mu=N.new('ShaderNodeVectorMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=tint; K.new(h.outputs[0],mu.inputs[0])
    di=N.new('ShaderNodeBsdfDiffuse'); K.new(mu.outputs[0],di.inputs[0])
    gr=N.new('ShaderNodeGroup'); gr.node_tree=amb_group(); K.new(mu.outputs[0],gr.inputs['Color']); gr.inputs['Rim'].default_value=rim; gr.inputs['Spec'].default_value=spec
    em=N.new('ShaderNodeEmission'); K.new(gr.outputs[0],em.inputs[0]); ad=N.new('ShaderNodeAddShader'); K.new(di.outputs[0],ad.inputs[0]); K.new(em.outputs[0],ad.inputs[1])
    last=ad.outputs[0]
    if alpha is not None:
        g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.4; K.new(alpha,g.inputs[0])
        t=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader'); K.new(g.outputs[0],x.inputs[0]); K.new(t.outputs[0],x.inputs[1]); K.new(last,x.inputs[2]); last=x.outputs[0]
    for l in list(out.inputs[0].links): K.remove(l)
    K.new(last,out.inputs[0])
    m.cycles.emission_sampling='NONE'
def base_tex(m):
    P=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
    if P and P[0].inputs['Base Color'].is_linked: return P[0].inputs['Base Color'].links[0].from_socket
def map_mats(tint=(.60,.84,1.20),gain=.95):
    A={'ML_5v5_zhiwu_D':'leaf','ML_5v5_zhiwu_02_D':'flower','ML_5v5_low_zdgrass_01_D':'grass'}; seen=set()
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        for m in o.data.materials:
            if not m or m.name in seen or not m.node_tree: continue
            seen.add(m.name); t=base_tex(m); al=None
            if t:
                k=t.node.image.name.split('.png')[0] if t.node.type=='TEX_IMAGE' else ''
                if k in A:
                    t.node.image=bpy.data.images.load(R0+f'tex/{A[k]}.png',check_existing=True); al=t.node.outputs[1]
            tw='tower' in m.name
            rebuild(m,t,al,gain=gain*(1.15 if tw else 1),tint=tint if not tw else (.8,.9,1.12),rim=.05 if not tw else .2,spec=.05 if not tw else .25)
def hero_mats(h,gain=1.35,sat=1.12,rim=.85,spec=.55):
    for o in h.mesh:
        for m in o.data.materials:
            if m and m.node_tree and not m.get('done'):
                t=base_tex(m)
                if t: rebuild(m,t,None,gain=gain,sat=sat,rim=rim,spec=spec); m['done']=1
def fastcycles(res=(1920,1080),spp=8,den=True,mb=True):
    setup(res,spp,mb,den); s=bpy.context.scene; c=s.cycles; c.max_bounces=0; c.diffuse_bounces=0; c.glossy_bounces=0; c.denoising_input_passes='RGB_ALBEDO'; c.denoising_quality='FAST'; c.pixel_filter_type='BLACKMAN_HARRIS'
    if s.world: s.world.cycles.sampling_method='NONE'
def key(o,path,t,v): 
    setattr(o,path,v); o.keyframe_insert(path,frame=t*FPS)
def gkey(tag,keys):
    g=amb_group()
    for t,v in keys: s=g.nodes[tag].outputs[0]; s.default_value=v; s.keyframe_insert('default_value',frame=t*FPS)
def gpos(tag,keys):
    n=amb_group().nodes[tag+'_pos']
    for t,p in keys:
        for i in range(3): n.inputs[i].default_value=p[i]; n.inputs[i].keyframe_insert('default_value',frame=t*FPS)
