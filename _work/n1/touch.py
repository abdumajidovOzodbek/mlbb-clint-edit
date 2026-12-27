# which bodies does the hero (and his swords) pass through, and where does everything lie (relative to the hero)
import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=R0+'bl/'+sys.argv[1]); s=bpy.context.scene; P=Vector((-5.0,-5.2,0)); st=int(sys.argv[2])
H={}
for o in s.objects:
    if o.type=='MESH' and o.parent and o.parent.type=='ARMATURE':
        a=o.parent; r=a.parent
        if r and r.name.split('_root')[0] in('lapu','martis','sun','gord'): H.setdefault(r.name,[]).append(o)
def tri(L):
    dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[]
    for o in L:
        if o.hide_render: continue
        e=o.evaluated_get(dg); m=e.to_mesh(); n=len(V); V+=[e.matrix_world@v.co for v in m.vertices]; F+=[tuple(n+i for i in p.vertices) for p in m.polygons]; e.to_mesh_clear()
    return V,F
s.frame_set(60); B={}
for n,L in H.items():
    if n.startswith('lapu'): continue
    V,F=tri(L); B[n]=BVHTree.FromPolygons(V,F); A=np.array([v-P for v in V]); A=A[A[:,2]>-.05]; print('T',n,'x',A[:,0].min().round(2),A[:,0].max().round(2),'y',A[:,1].min().round(2),A[:,1].max().round(2),'top',A[:,2].max().round(2),'low',round(min(v.z for v in V),2))
K=list(B); print('T body-body',[(a,b,len(B[a].overlap(B[b]))) for i,a in enumerate(K) for b in K[i+1:] if B[a].overlap(B[b])])
sw=np.zeros(72); 
for f in range(int(sys.argv[3]) if len(sys.argv)>3 else 0,int(sys.argv[4]) if len(sys.argv)>4 else s.frame_end,st):
    s.frame_set(f); L=[n for n in H if n.startswith('lapu')][0]; V,F=tri(H[L]); T=BVHTree.FromPolygons(V,F); A=np.array([v-P for v in V]); lo=A[(A[:,2]<.75)]
    if len(lo):
        an=((np.degrees(np.arctan2(lo[:,1],lo[:,0]))+360)%360//5).astype(int); np.maximum.at(sw,an,np.hypot(lo[:,0],lo[:,1]))
    h={n:len(T.overlap(B[n])) for n in B}; h={k:v for k,v in h.items() if v}
    print('T',f,h,'zmin',round(A[:,2].min(),2))
print('T reach by angle',[(i*5,round(float(x),1)) for i,x in enumerate(sw) if i%3==0])
