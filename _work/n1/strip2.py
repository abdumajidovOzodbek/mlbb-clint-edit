import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
from PIL import Image,ImageDraw
n=sys.argv[1]; acts=sys.argv[2].split(','); out=sys.argv[3]
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
h=Hero(n); s.world=bpy.data.worlds.new('w'); setup((250,250),4,False,False); s.cycles.max_bounces=0; s.world.cycles.sampling_method='NONE'
for o in h.mesh:
    for m in o.data.materials:
        if not m.node_tree: continue
        nt=m.node_tree; b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED']; ou=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]
        if b and b[0].inputs['Base Color'].is_linked:
            e=nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=1.5; nt.links.new(b[0].inputs['Base Color'].links[0].from_socket,e.inputs[0]); nt.links.new(e.outputs[0],ou.inputs[0])
bpy.ops.mesh.primitive_plane_add(size=8); 
C=cam(); C.data.type='ORTHO'; C.data.ortho_scale=5.2; look(C,(9,-9,5),(0,0,1.45))
K=12; S=Image.new('RGB',(K*250,len(acts)*250)); s.render.image_settings.file_format='PNG'; s.render.filepath=R0+f'an/_s{out}.png'
for r,a in enumerate(acts):
    d=h.dur(a); P=[]
    for j in range(K):
        sec=d*j/(K-1); P=h.pose([(0,a,[(0,sec)],0)],0)
        for b,(l,q,sc) in P.items(): pb=h.arm.pose.bones[b]; pb.location=l; pb.rotation_quaternion=q; pb.scale=sc
        if h.arm.animation_data: h.arm.animation_data.action=None
        bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
        im=Image.open(s.render.filepath).convert('RGB'); ImageDraw.Draw(im).text((4,4),f'{a} {sec:.2f}',fill=(255,255,0)); S.paste(im,(j*250,r*250))
S.save(R0+f'an/S_{out}.jpg',quality=90)
