import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
import time
bpy.ops.wm.open_mainfile(filepath=R0+'bl/t1.blend'); s=bpy.context.scene
def T(l):
    t=time.time(); bpy.ops.render.render(); print('TIME',l,round(time.time()-t,1),flush=True)
s.render.threads_mode='FIXED'; s.render.threads=4
T('first'); T('again')
s.cycles.use_denoising=False; T('noden')
for o in list(bpy.data.objects):
    if o.type=='MESH' and any(m and any(k in m.name for k in('outside_leaf','plant')) for m in o.data.materials): bpy.data.objects.remove(o)
T('noleaf'); T('noleaf2')
s.cycles.max_bounces=0; T('nobounce')
s.cycles.samples=4; T('4spp')
