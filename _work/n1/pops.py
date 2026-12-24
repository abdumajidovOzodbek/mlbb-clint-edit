# find sudden jumps: bone positions/rotations per frame for each hero, at 60 fps
import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
bpy.ops.wm.open_mainfile(filepath=R0+'bl/'+sys.argv[1]); s=bpy.context.scene
A=[o for o in s.objects if o.type=='ARMATURE']; f0,f1=int(sys.argv[2]),int(sys.argv[3]); P={a.name:[] for a in A}
for f in range(f0,f1):
    s.frame_set(f)
    for a in A: P[a.name].append([(a.matrix_world@b.matrix).translation[:] for b in a.pose.bones])
for a in A:
    X=np.array(P[a.name]); v=np.diff(X,axis=0); ac=np.linalg.norm(np.diff(v,axis=0),axis=2); sp=np.linalg.norm(v,axis=2); n=[b.name for b in a.pose.bones]
    par=a.parent.name if a.parent else ''
    r=[]
    for i in range(1,len(ac)-1):
        j=int(np.argmax(ac[i])); 
        if ac[i,j]>.28: r.append((i+f0+1,round((i+f0+1)/60,2),n[j],round(float(ac[i,j]),2),int((ac[i]>.28).sum())))
    print('==',a.name,par,len(n)); [print('  J',*x) for x in r[:70]]
