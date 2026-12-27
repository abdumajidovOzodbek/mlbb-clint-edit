import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
bpy.ops.wm.open_mainfile(filepath=R0+'bl/pose1.blend'); s=bpy.context.scene
a=[o for o in s.objects if o.type=='ARMATURE' and o.parent and o.parent.name=='lapu_root'][0]
for f in(60,112,118,124,200): s.frame_set(f); M={b:a.matrix_world@a.pose.bones[b].matrix.translation for b in('Bip001 Prop1','Bip001 Prop2','Bip001 R Hand','Bip001 L Hand')}; print('T',f,[round((M[p]-M[h]).length,2) for p in('Bip001 Prop1','Bip001 Prop2') for h in('Bip001 R Hand','Bip001 L Hand')])
