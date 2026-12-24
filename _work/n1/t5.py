import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
import time
bpy.ops.wm.open_mainfile(filepath=R0+'bl/t1.blend'); s=bpy.context.scene
s.world.cycles.sampling_method='NONE'
def T(l,f=None):
    t=time.time(); 
    if f: s.frame_set(f)
    bpy.ops.render.render(); print('TIME',l,round(time.time()-t,1),flush=True)
s.cycles.use_denoising=False
s.render.resolution_percentage=5; T('warm')
s.render.resolution_percentage=100
for spp in(1,4,16): s.cycles.samples=spp; T(f'{spp}spp',1+spp%2)
s.cycles.max_bounces=0;s.cycles.diffuse_bounces=0; T('16 nob')
s.cycles.use_denoising=True; T('16 nob den')
s.cycles.denoising_input_passes='RGB'; T('den rgb')
s.cycles.denoising_quality='FAST'; T('den rgb fast')
s.cycles.use_denoising=False; s.render.use_motion_blur=True; T('16 nob mb',2)
