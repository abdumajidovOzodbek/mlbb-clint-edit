import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
import time
bpy.ops.wm.open_mainfile(filepath=R0+'bl/t1.blend'); s=bpy.context.scene
s.cycles.use_denoising=False; s.cycles.samples=4; s.world.cycles.sampling_method='NONE'
def T(l,f=None):
    t=time.time(); 
    if f: s.frame_set(f)
    bpy.ops.render.render(); print('TIME',l,round(time.time()-t,1),flush=True)
T('0'); s.render.resolution_percentage=5; T('tiny',2);T('tiny',1)
M=[o for o in bpy.data.objects if o.type=='MESH' and not o.parent or (o.type=='MESH' and o.parent and o.parent.type!='ARMATURE')]
print('TIME n',len(M))
for o in bpy.data.objects: o.select_set(False)
for o in M: o.data=o.data.copy() if o.data.users>1 else o.data; o.modifiers.clear(); o.select_set(True)
bpy.context.view_layer.objects.active=M[0]; bpy.ops.object.join()
T('joined',2); T('joined',1)
for h in [o for o in bpy.data.objects if o.type=='ARMATURE']: 
    for c in h.children: c.hide_render=True
T('nohero',2); T('nohero',1); 
for i in bpy.data.images:
    if i.size[0]>1100: print('TIME img',i.name,i.size[:],i.is_float)
s.world.use_nodes=False; T('noworld',2);T('noworld',1)
