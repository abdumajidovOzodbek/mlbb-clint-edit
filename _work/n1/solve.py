# find places for the five bodies so that nothing touches anything during both end shots
import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
P=Vector((-5.0,-5.2,0)); G=.06
def meshes(s,pre): return {r.name:[o for o in s.objects if o.type=='MESH' and o.parent and o.parent.parent==r] for r in s.objects if r.name.startswith(pre) and r.name.split('.')[0].endswith('_root')}
def pts(L,core=False):
    dg=bpy.context.evaluated_depsgraph_get(); R=[]
    for o in L:
        if o.hide_render: continue
        ok=None
        if core:
            nm={g.index:g.name for g in o.vertex_groups}; ok=[sum(k.weight for k in v.groups if nm[k.group].startswith('Bip001') and 'Prop' not in nm[k.group])>.8 for v in o.data.vertices]
        e=o.evaluated_get(dg); m=e.to_mesh(); W=np.array(e.matrix_world); C=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',C); C=C.reshape(-1,3)@W[:3,:3].T+W[:3,3]; e.to_mesh_clear(); R.append(C[ok] if core else C)
    return np.concatenate(R)
hero=[]; body={}
for w in('1','2'):
    bpy.ops.wm.open_mainfile(filepath=R0+f'bl/pose{w}.blend'); s=bpy.context.scene; s.frame_set(60)
    if w=='1':
        for n in('martis','gord','sun'):
            r=n+'_root'; L=meshes(s,n)[r]; A=pts(L); C=pts(L,n!='gord'); o=s.objects[r]; low=np.percentile(C[:,2],2); print('T',n,'body low',round(float(low),2),'5%',round(float(np.percentile(C[:,2],5)),2)); a=-o.rotation_euler.z; Q=A-np.array(o.location); Q=Q[(Q[:,2]>-.02)&(np.hypot(Q[:,0],Q[:,1])<5)]; body[n]=np.stack([Q[:,0]*np.cos(a)-Q[:,1]*np.sin(a),Q[:,0]*np.sin(a)+Q[:,1]*np.cos(a)],1); print('T ',n,'top',Q[:,2].max().round(2),'n',len(Q))
    L=meshes(s,'lapu')['lapu_root']
    for f in range(0,s.frame_end,4):
        s.frame_set(f); A=pts(L)-np.array(P); hero.append(A[A[:,2]<.85][:,:2])
hero=np.concatenate(hero); np.savez(R0+'solve.npz',hero=hero,**body); print('T hero reach',np.hypot(hero[:,0],hero[:,1]).max().round(2),'x',hero[:,0].min().round(2),hero[:,0].max().round(2),'y',hero[:,1].min().round(2),hero[:,1].max().round(2))
