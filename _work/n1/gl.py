import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
bpy.ops.wm.read_factory_settings(use_empty=True); h=Hero('gord'); h.bake([(0,'verigo',[(0,.1),(1,.6)],0)],0,.2,[(0,Vector((0,0,0)))],[(0,0)])
bpy.context.scene.frame_set(5); dg=bpy.context.evaluated_depsgraph_get(); o=h.mesh[0]; e=o.evaluated_get(dg); me=e.data
from collections import defaultdict
d=defaultdict(list)
for v0,v in zip(o.data.vertices,me.vertices):
    g=max(v0.groups,key=lambda g:g.weight); d[o.vertex_groups[g.group].name].append((e.matrix_world@v.co)[:])
for k,v in sorted(d.items(),key=lambda x:-len(x[1])): a=np.array(v); print('B',k,len(a),np.round(a.min(0),2),np.round(a.max(0),2))
