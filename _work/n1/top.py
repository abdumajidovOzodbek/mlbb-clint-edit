import bpy,sys,time,math
bpy.ops.wm.open_mainfile(filepath='bl/map.blend')
s=bpy.context.scene
import glob,os
tx={os.path.basename(p).lower():p for p in glob.glob('mdl/map/textures/*')}
for m in bpy.data.materials:
    if not m.node_tree: continue
    nt=m.node_tree; T=[t for t in nt.nodes if t.type=='TEX_IMAGE' and t.image]
    print('M',m.name,[(t.image.name,t.image.has_data or t.image.size[0],[l.to_socket.name for l in t.outputs[0].links]+['A:'+l.to_socket.name for l in t.outputs[1].links]) for t in T])
bpy.context.view_layer.update()
w=bpy.data.worlds.new('w'); s.world=w
s.render.engine='CYCLES'; s.cycles.samples=4; s.cycles.use_denoising=False; s.cycles.max_bounces=0
s.view_settings.view_transform='Standard'
for m in bpy.data.materials:
    if not m.node_tree: continue
    nt=m.node_tree; T=[t for t in nt.nodes if t.type=='TEX_IMAGE' and t.image]
    out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL']
    if not out: continue
    e=nt.nodes.new('ShaderNodeEmission')
    if T: nt.links.new(T[0].outputs[0],e.inputs[0])
    nt.links.new(e.outputs[0],out[0].inputs[0])
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o
c.type='ORTHO'; c.ortho_scale=290; c.clip_end=2000; o.location=(-50,-33,600)
s.render.resolution_x=1800; s.render.resolution_y=1700
t=time.time(); s.render.filepath='//../b/top.jpg'; s.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True); print('T',time.time()-t)
