import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
for n in('gord','sun','martis','lapu'):
    h=Hero(n); print('A',n,{a:round(h.dur(a),2) for a in sorted(h.acts)})
    for a in('run','fight_idle','verigo'):
        if a in h.acts:
            r=[]
            for t in(0,.15,.3,.45): p=h.arm.matrix_basis@h.fk(h.sample(a,t))[[b for b in h.bn if 'Pelvis' in b][0]].translation; r.append([round(x*1.3,2) for x in p])
            print('A  ',a,r)
