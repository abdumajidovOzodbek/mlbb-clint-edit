import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
bpy.ops.wm.open_mainfile(filepath=R0+'bl/base.blend'); s=bpy.context.scene; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
from collections import defaultdict
T={}
def px(im):
    if im.name not in T: a=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); T[im.name]=a.reshape(im.size[1],im.size[0],4)
    return T[im.name]
def col(x,y):
    ok,loc,n,i,o,m=s.ray_cast(dg,Vector((x,y,2.0)),Vector((0,0,-1)))
    if not ok: return None
    me=o.evaluated_get(dg).data; p=me.polygons[i]; mat=o.data.materials[p.material_index]
    from mathutils.geometry import barycentric_transform as B
    im=[t.image for t in mat.node_tree.nodes if t.type=='TEX_IMAGE'][0]; mi=o.matrix_world.inverted()@loc
    v=[me.vertices[k].co for k in p.vertices[:3]]; uv=[me.uv_layers.active.data[l].uv.to_3d() for l in list(p.loop_indices)[:3]]
    q=B(mi,*v,*uv); a=px(im); return o.name,mat.name,a[int((q.y%1)*a.shape[0])%a.shape[0],int((q.x%1)*a.shape[1])%a.shape[1],:3]
def strip(name,pts):
    d=defaultdict(list)
    for x,y in pts:
        c=col(x,y)
        if c: d[c[:2]].append(c[2])
    for k,v in d.items(): print(name,k,len(v),np.round(np.mean(v,0),3))
xs=np.linspace(-9,3.5,80)
strip('above',[(x,-4.9) for x in xs]); strip('below',[(x,-5.5) for x in xs])
ys=np.linspace(-14,8,80); strip('left',[(-5.5,y) for y in ys]); strip('right',[(-4.7,y) for y in ys])
