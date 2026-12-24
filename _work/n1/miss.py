import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
for n,ac in(('lapu','fight_idle2'),('martis','fight_idle'),('gord','dead'),('sun','fight_idle')):
    h=Hero(n); ac=ac if ac in h.acts else sorted(h.acts)[0]; K={k[0] for k in h.curves(ac)}; miss=[]
    for b in h.bones:
        if b.name in K: continue
        w=sum(1 for m in h.mesh if b.name in m.vertex_groups for v in m.data.vertices for g in v.groups if g.group==m.vertex_groups[b.name].index and g.weight>.3)
        if w: miss.append((b.name,b.parent.name if b.parent else '',w))
    print('H',n,ac,'bones',len(h.bones),'keyed',len(K),'missing+used',len(miss),miss[:60])
