import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
bpy.ops.wm.read_factory_settings(use_empty=True)
h=Hero('lapu')
def off(M,p,hd): return (M['Bip001 '+hd+' Hand'].inverted()@M[p])
for a in sorted(h.acts):
    r=[]
    for k in(0.0,.25,.5,.8):
        M=h.fk(h.sample(a,h.dur(a)*k)); r.append([round((M[p].translation-M['Bip001 '+x+' Hand'].translation).length,2) for p in('Bip001 Prop1','Bip001 Prop2') for x in 'RL'])
    print('H',a,r)
