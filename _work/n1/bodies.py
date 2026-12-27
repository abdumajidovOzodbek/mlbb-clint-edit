import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
bpy.ops.wm.open_mainfile(filepath=R0+'bl/pose1.blend'); s=bpy.context.scene; s.render.resolution_x=640; s.render.resolution_y=400; s.cycles.samples=6; s.render.image_settings.file_format='JPEG'; s.render.threads_mode='FIXED'; s.render.threads=4
s.frame_set(60); c=s.camera; c.animation_data_clear(); c.data.animation_data_clear(); c.data.lens=40; P=Vector((-5,-5.2,0))
for n,p in(('martis_root',(-1.6,-.4)),('gord_root',(1.8,-.6)),('sun_root',(-3.2,1)),('sun_root.001',(.6,3.2)),('sun_root.002',(3.2,1.6))):
    g=P+Vector((*p,.3)); look(c,g+Vector((.6,-4.2,2.2)),g)
    for o in s.objects:
        if o.type=='MESH' and o.parent and o.parent.parent and '_root' in o.parent.parent.name: o.hide_render=o.parent.parent.name!=n
    s.render.filepath=R0+f'pv/bd_{n}.jpg'; bpy.ops.render.render(write_still=True)
