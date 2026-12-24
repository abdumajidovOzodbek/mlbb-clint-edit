import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
h=Hero('sun'); print('A',sorted(h.acts))
D=h.curves('fight_idle')
R={b.name:b.matrix_local for b in h.bones}
for b in h.bones:
    if any(k in b.name for k in('Thigh','Calf','Foot','Bone Cloth','Toe')):
        ch=[k[1][:3]+str(k[2]) for k in D if k[0]==b.name]; P=h.sample('fight_idle',.3)[b.name]; Q=h.sample('dead',1.4)[b.name]; rest=(b.parent.matrix_local.inverted()@b.matrix_local)
        me=[(m.name[-10:],sum(1 for v in m.data.vertices for g in v.groups if g.group==m.vertex_groups[b.name].index and g.weight>.4)) for m in h.mesh if b.name in m.vertex_groups]
        print('B',b.name,'<',b.parent.name,'len',round(rest.translation.length,3),'keys',len(ch),'loc',[round(x,3) for x in P[0]],'rot',round(math.degrees(P[1].angle),1),'sc',[round(x,2) for x in P[2]],'| dead loc',[round(x,3) for x in Q[0]],'rot',round(math.degrees(Q[1].angle),1),me)
