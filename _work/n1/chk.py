import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
bpy.ops.wm.open_mainfile(filepath=R0+'bl/base.blend'); s=bpy.context.scene; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
print('Hx','     ',*[f'{x:6.1f}' for x in np.arange(-9,-1,.6)])
for y in np.arange(2.4,-7.6,-.6): 
    r=[]
    for x in np.arange(-9,-1,.6):
        ok,l,*_=s.ray_cast(dg,Vector((x,y,9)),Vector((0,0,-1))); r.append(f'{l.z:6.2f}' if ok else '  none')
    print('Hy',f'{y:5.1f}',*r)
for n,acts in(('lapu',['skill2_1','attack1_1','attack2_1','attack3_1','attack4_1','skill1_1','fight_idle2','skill3']),('martis',['fight_idle','verigo','attack1','attack2','attack3','attack4','skill1','dead']),('sun',['fight_idle','dead','skill3','verigo','attack1'])):
    h=Hero(n)
    for a in acts:
        if a not in h.acts: print('D',n,a,'-'); continue
        d=h.dur(a); r=[]
        for t in np.arange(0,d+.01,.1):
            M=h.fk(h.sample(a,t)); p=h.arm.matrix_basis@M['Bip001 Pelvis'].translation; r.append((round(-p.y*1.3,1),round(p.z*1.3,1)))
        print('D',n,a,round(d,2),r[:16])
