import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
import time
bpy.ops.wm.open_mainfile(filepath=R0+'bl/t1.blend'); s=bpy.context.scene
s.cycles.use_denoising=False; s.cycles.samples=4
def T(l,f=None):
    t=time.time(); 
    if f: s.frame_set(f)
    bpy.ops.render.render(); print('TIME',l,round(time.time()-t,1),flush=True)
print('persist',s.render.use_persistent_data, 'imgs',sum(i.size[0]*i.size[1] for i in bpy.data.images)/1e6)
s.world.cycles.sampling_method='NONE'
T('world none'); T('w2'); T('frame',2)
