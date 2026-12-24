import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from mats import *
import time
bpy.ops.wm.open_mainfile(filepath=R0+'bl/base.blend'); s=bpy.context.scene
which,spp=sys.argv[1],int(sys.argv[2])
map_mats(); W=world(rot=.0,strength=.55); fastcycles((1280,720),spp,mb=False)
light('SUN','key',(0,0,50),(.50,.72,1.0),1.5,.02,target=(-14,-16,20))
for n,p,y in(('lapu',(-3,-3.2,0),90),('martis',(-5.2,-2.4,0),20),('sun',(-.8,-3.6,0),-90),('gord',(-6.5,-4.5,0),60)):
    h=Hero(n); h.root.scale=(1.3,)*3; hero_mats(h)
    act={'lapu':'city_idle','martis':'fight_idle','sun':'fight_idle','gord':'fight_idle'}[n]
    h.bake([(0,act,[(0,.2),(1,1.2)],0)],0,.05,[(0,Vector(p))],[(0,y)])
s.frame_set(1); C=cam()
gpos('fire',[(0,(-3,-4.5,1.2))]); gkey('fire',[(0,1.2 if which!='game' else 0)])
if which=='game':
    C.data.angle=math.radians(40); a=math.radians(50); tgt=Vector((-1,-1.5,0)); look(C,tgt+Vector((0,-math.cos(a),math.sin(a)))*31,tgt)
elif which=='low': C.data.angle=math.radians(62); look(C,(-5.5,-10,1.0),(-2.6,-2,2.6),0)
elif which=='hi': C.data.angle=math.radians(45); look(C,(3,-13,7),(-3,-3,1.2),0)
s.render.image_settings.file_format='JPEG'; s.render.filepath=R0+f'an/u_{which}.jpg'
t=time.time(); bpy.ops.render.render(write_still=True); print('TIME',which,round(time.time()-t,1))
t=time.time(); s.frame_set(2); bpy.ops.render.render(); print('TIME2',which,round(time.time()-t,1))
