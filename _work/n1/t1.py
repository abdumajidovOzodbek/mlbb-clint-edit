import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
import time
bpy.ops.wm.open_mainfile(filepath=R0+'bl/base.blend')
which=sys.argv[1]
setup((1280,720),16,mb=False)
map_mats(); W=world()
light('SUN','key',(0,0,50),(.55,.75,1.0),3.2,.03,target=(12,14,20))
light('SUN','fill',(0,0,50),(.55,.35,1.0),.9,.4,target=(-20,-10,30))
Hs={}
for n,p,y in(('lapu',(-3,-3.2,0),90),('martis',(-4.8,-2.4,0),20),('sun',(-1.2,-3.6,0),-90),('gord',(-6,-4.5,0),60)):
    h=Hero(n); Hs[n]=h; h.root.scale=(1.3,)*3
    act={'lapu':'city_idle','martis':'fight_idle','sun':'fight_idle','gord':'verigo'}[n]
    h.bake([(0,act,[(0,.2),(1,1.2)],0)],0,.05,[(0,Vector(p))],[(0,y)])
    for m in h.mesh:
        for mm in m.data.materials: hero_mat(mm)
s=bpy.context.scene; s.frame_set(1); C=cam()
if which=='game':
    C.data.angle=math.radians(40); a=math.radians(50); tgt=Vector((-1,-1.5,0)); look(C,tgt+Vector((0,-math.cos(a),math.sin(a)))*31,tgt)
elif which=='low':
    C.data.angle=math.radians(62); look(C,(-5.5,-10,1.0),(-2.6,-2,2.6),0)
elif which=='low2':
    C.data.angle=math.radians(50); look(C,(4,-8,1.6),(-3.6,-3,2.2),0)
elif which=='line':
    C.data.angle=math.radians(30); look(C,(-3.7,-15,2.5),(-3.7,-3,1.5),0)
s.render.image_settings.file_format='JPEG'; s.render.filepath=R0+f'an/t_{which}.jpg'
t=time.time(); bpy.ops.render.render(write_still=True); print('TIME',which,time.time()-t)
t=time.time(); s.frame_set(2); bpy.ops.render.render(write_still=False); print('TIME2',which,time.time()-t)
if which=='game': bpy.ops.wm.save_as_mainfile(filepath=R0+'bl/t1.blend')
