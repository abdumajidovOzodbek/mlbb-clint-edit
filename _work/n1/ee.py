import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
import time
bpy.ops.wm.open_mainfile(filepath=R0+'bl/t1.blend'); s=bpy.context.scene
s.render.engine='BLENDER_EEVEE'; e=s.eevee; e.taa_render_samples=int(sys.argv[1]); s.render.use_motion_blur=False
s.render.image_settings.file_format='PNG'
for f in(1,2):
    t=time.time(); s.frame_set(f); s.render.filepath=R0+f'an/ee{f}.png'; bpy.ops.render.render(write_still=True); print('TIME',f,round(time.time()-t,1),flush=True)
