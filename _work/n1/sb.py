import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
h=Hero('sun'); print('T',h.weapoff.keys(),[ (o.name,len(o.data.vertices)) for o in h.mesh])

for o in h.mesh:
    print('T',o.name,'dims',o.dimensions[:],'groups',len(o.vertex_groups),[g.name for g in o.vertex_groups][:4],'mods',[m.type for m in o.modifiers],'parent',o.parent.name,o.parent_type,o.parent_bone)
    from collections import Counter
    C=Counter(o.vertex_groups[max(v.groups,key=lambda k:k.weight).group].name for v in o.data.vertices if len(v.groups)); print('T   ',C.most_common(4),'none',sum(not len(v.groups) for v in o.data.vertices))
