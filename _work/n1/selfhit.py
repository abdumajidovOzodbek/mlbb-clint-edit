# does a sword pass through the hero's own body? triangles touching, per frame, not counting the area around the hands
import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=R0+'bl/'+sys.argv[1]); s=bpy.context.scene; r=s.objects['lapu_root']; a=[o for o in s.objects if o.type=='ARMATURE' and o.parent==r][0]; M=[o for o in s.objects if o.type=='MESH' and o.parent==a]
sw=[o for o in M if o.name.startswith('Object00')]; bd=[o for o in M if o not in sw]
def geo(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); V=[e.matrix_world@v.co for v in m.vertices]; F=[tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return V,F
for f in range(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])):
    s.frame_set(f); H=[a.matrix_world@a.pose.bones[f'Bip001 {q} Hand'].matrix.translation for q in 'RL']; B=[geo(o) for o in bd]; R=[]; T=[]
    for o in sw:
        V,F=geo(o); t=BVHTree.FromPolygons(V,F); T.append(t); n=0
        for VB,FB in B:
            for i,j in t.overlap(BVHTree.FromPolygons(VB,FB)):
                c=VB[FB[j][0]]; n+=min((c-h).length for h in H)>.55
        R.append(n)
    print('T',f,'sword-body',R,'sword-sword',len(T[0].overlap(T[1])))
