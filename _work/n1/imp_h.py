import bpy,sys
from mathutils import Vector
n=sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
if n=='gord': bpy.ops.import_scene.fbx(filepath='mdl/gord/source/hero_Gord.fbx')
else: bpy.ops.import_scene.gltf(filepath=f'mdl/{n}.glb')
bpy.context.scene.render.fps=60 if False else 24
bpy.context.view_layer.update()
print('==',n,[(o.name,o.type,o.parent.name if o.parent else None,[round(x,2) for x in o.dimensions],[round(s,3) for s in o.scale]) for o in bpy.data.objects if o.type in('MESH','ARMATURE')])
print([(a.name,[round(x) for x in a.frame_range]) for a in bpy.data.actions])
for m in bpy.data.materials: print(m.name,m.blend_method if hasattr(m,'blend_method') else '',[(t.image.name,t.image.size[:],[l.to_socket.name for l in t.outputs[0].links]) for t in m.node_tree.nodes if t.type=='TEX_IMAGE' and t.image])
for a in [o for o in bpy.data.objects if o.type=='ARMATURE']: print(a.name,len(a.data.bones),[b.name for b in a.data.bones][:160])
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=f'/tmp/claude-0/s/865274369941/scratchpad/n1/bl/{n}.blend')
