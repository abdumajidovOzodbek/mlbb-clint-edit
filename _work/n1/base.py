# cut the map to the turret area; tower base -> origin, game "up" -> +Y, game "right" -> +X
import bpy,math
from mathutils import Matrix,Vector
bpy.ops.wm.open_mainfile(filepath='bl/map.blend')
bpy.context.view_layer.update()
tw=bpy.data.objects['ML_5v5_bluetower_low_01.017']
c=sum((tw.matrix_world@Vector(v) for v in tw.bound_box),Vector())/8
gz=min((tw.matrix_world@Vector(v)).z for v in tw.bound_box)
dg=bpy.context.evaluated_depsgraph_get()
hit=bpy.context.scene.ray_cast(dg,Vector((c.x+4,c.y+4,330)),Vector((0,0,-1)))
print('tower',c,gz,'ground',hit[1],hit[4].name)
M=Matrix.Rotation(math.radians(-135),4,'Z')@Matrix.Translation(-Vector((c.x,c.y,hit[1].z)))
# check: game up dir in map (-.707,-.707) -> should be +Y
print('up',M.to_3x3()@Vector((-.7071,-.7071,0)),'right',M.to_3x3()@Vector((-.7071,.7071,0)))
top=[o for o in bpy.data.objects if o.parent is None]
for o in top: o.matrix_world=M@o.matrix_world
bpy.context.view_layer.update()
rm=0
for o in list(bpy.data.objects):
    if o.type!='MESH':
        continue
    P=[o.matrix_world@Vector(v) for v in o.bound_box]
    a=[min(p[i] for p in P) for i in range(3)]; z=[max(p[i] for p in P) for i in range(3)]
    d=math.hypot(max(a[0],0,-z[0]),max(a[1],0,-z[1]))
    big=max(z[0]-a[0],z[1]-a[1])
    if (d>75 and big<40): bpy.data.objects.remove(o); rm+=1; continue
    if d<14 : print('N',o.name,[round(x,1) for x in a],[round(x,1) for x in z],[m.name for m in o.data.materials])
print('removed',rm,'left',len(bpy.data.objects))
for i in bpy.data.images:
    if i.users and i.size[0]: pass
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath='/tmp/claude-0/s/865274369941/scratchpad/n1/bl/base.blend')
