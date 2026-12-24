import bpy,glob
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=glob.glob('mdl/map/source/*.fbx')[0])
bpy.ops.wm.save_as_mainfile(filepath='/tmp/claude-0/s/865274369941/scratchpad/n1/bl/map.blend')
from mathutils import Vector
lo=Vector((1e9,)*3);hi=-lo;n=0
L=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    c=[o.matrix_world@Vector(v) for v in o.bound_box]
    a=Vector([min(p[i] for p in c) for i in range(3)]);z=Vector([max(p[i] for p in c) for i in range(3)])
    for i in range(3): lo[i]=min(lo[i],a[i]);hi[i]=max(hi[i],z[i])
    n+=len(o.data.polygons); L.append((o.name,len(o.data.polygons),[round(x,1) for x in (a+z)/2],[round(x,1) for x in z-a],[m.name if m else None for m in o.data.materials][:4]))
print('OBJ',len(L),'polys',n,'lo',lo,'hi',hi)
for l in sorted(L,key=lambda l:-l[1])[:70]: print(l)
print('IMG',[(i.name,i.filepath,i.size[:]) for i in bpy.data.images][:50])
print('MAT',[(m.name,[t.image.name if t.image else None for t in m.node_tree.nodes if t.type=='TEX_IMAGE']) for m in bpy.data.materials if m.node_tree])
