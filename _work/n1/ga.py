import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
bpy.ops.wm.read_factory_settings(use_empty=True); h=Hero('lapu'); print('DUR',h.dur('attack4_1'),h.dur('fight_idle2'))
for k in (.5,.85,1.0,1.2,1.4): M=h.fk(h.sample('attack4_1',min(k,h.dur('attack4_1')))); print('Z',k,[round(M[b].translation.z if abs(M[b].translation.z)>.01 else 0,2) for b in('Bip001 Head','Bip001 Pelvis')])
