import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
import time
bpy.ops.wm.open_mainfile(filepath=R0+'bl/t1.blend'); s=bpy.context.scene
s.world.cycles.sampling_method='NONE'; s.render.image_settings.file_format='PNG'
mode=sys.argv[1]
def T(l,f=None):
    t=time.time(); 
    if f: s.frame_set(f)
    s.render.filepath=R0+f'an/q_{l}.png'; bpy.ops.render.render(write_still=True); print('TIME',mode,l,round(time.time()-t,1),flush=True)
s.cycles.use_denoising=False
if mode=='a':
    s.cycles.samples=16; T('p16a',1); T('p16b',2); s.cycles.samples=1; T('p1',1)
if mode=='b':
    s.render.use_persistent_data=False; s.cycles.samples=16; T('n16a',1); T('n16b',2); s.cycles.samples=1; T('n1',1)
if mode=='c':
    s.render.use_motion_blur=True; s.cycles.samples=16; T('m16a',1); T('m16b',2); s.cycles.samples=64; T('m64',2)
