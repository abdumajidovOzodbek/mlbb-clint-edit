import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
bpy.ops.wm.open_mainfile(filepath=R0+'bl/fight.blend'); s=bpy.context.scene
s.render.resolution_x=640; s.render.resolution_y=480; s.cycles.samples=8; s.render.image_settings.file_format='JPEG'
r=bpy.data.objects['sun1_root']; a=[c for c in r.children if c.type=='ARMATURE'][0]
c=bpy.data.objects.new('cc',bpy.data.cameras.new('cc')); s.collection.objects.link(c); s.camera=c; c.data.lens=45
for k,f in enumerate((60,140,240)):
    s.frame_set(f); g=(a.matrix_world@a.pose.bones['Bip001 Pelvis'].matrix).translation.copy(); c.location=g+Vector((2.2,-3.6,2.0)); c.rotation_mode='QUATERNION'; c.rotation_quaternion=(g-c.location).to_track_quat('-Z','Y'); s.render.filepath=f'{R0}pv/sc_{k}.jpg'; bpy.ops.render.render(write_still=True)
    if f in(240,):
        for m in [x for x in s.objects if x.type=='MESH' and x.parent==a]:
            e=m.evaluated_get(bpy.context.evaluated_depsgraph_get()); co=np.array([(e.matrix_world@v.co)[:] for v in e.data.vertices]); print('M',f,m.name,len(co),co.min(0).round(2),co.max(0).round(2))
        for b in a.pose.bones:
            w=(a.matrix_world@b.matrix).translation
            if False: print('B',b.name,b.parent.name if b.parent else '',[round(x,2) for x in w])
