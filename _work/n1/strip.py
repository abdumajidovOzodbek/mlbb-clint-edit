import bpy,sys,time,math
import numpy as np
n=sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=f'bl/{n}.blend')
s=bpy.context.scene
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
if arm.animation_data:
    for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
if n=='gord': arm.scale=(1,1,1) if False else arm.scale
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
s.render.engine='CYCLES'; s.cycles.samples=4; s.cycles.use_denoising=False; s.cycles.max_bounces=0; s.cycles.transparent_max_bounces=8
s.view_settings.view_transform='Standard'
for m in bpy.data.materials:
    if not m.node_tree: continue
    nt=m.node_tree; b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED']
    if not b: continue
    b=b[0]; bc=b.inputs['Base Color']
    out=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]
    if bc.is_linked:
        e=nt.nodes.new('ShaderNodeEmission'); nt.links.new(bc.links[0].from_socket,e.inputs[0]); nt.links.new(e.outputs[0],out.inputs[0])
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o
bpy.context.view_layer.update()
k=1.0
h=2.2
if n=='gord':
    ms=[o for o in bpy.data.objects if o.type=='MESH'][0]; h=max(ms.dimensions); print('gord h',h,arm.rotation_euler[:],arm.matrix_world)
c.type='ORTHO'; c.ortho_scale=h*2.1
from mathutils import Vector
d=Vector((0.55,-1,0.45)).normalized()*h*10; o.location=Vector((0,0,h*.45))+d; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); c.clip_end=h*100; c.clip_start=h*.01
R=170; s.render.resolution_x=s.render.resolution_y=R; s.render.image_settings.file_format='PNG'
from PIL import Image,ImageDraw
acts=sorted(bpy.data.actions,key=lambda a:a.name); K=8
S=Image.new('RGB',(K*R,len(acts)*R))
for r,a in enumerate(acts):
    arm.animation_data.action=a
    try: arm.animation_data.action_slot=a.slots[0]
    except Exception as e: print(e)
    f0,f1=a.frame_range
    for j in range(K):
        s.frame_set(int(f0+(f1-f0)*j/(K-1)))
        s.render.filepath=f'/tmp/claude-0/s/865274369941/scratchpad/n1/an/_{n}.png'; bpy.ops.render.render(write_still=True)
        S.paste(Image.open(s.render.filepath).convert('RGB'),(j*R,r*R))
    ImageDraw.Draw(S).text((3,r*R+2),f'{a.name} {int(f1)}',fill=(255,255,0))
S.save(f'an/{n}.jpg',quality=88); print('ok',S.size)
