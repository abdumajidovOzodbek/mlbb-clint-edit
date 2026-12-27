# end poses. 1: video 18.00..22.95 (T0..4.95)  2: video 22.55..25.60 (T0..3.05)
import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from vfx import *
W=sys.argv[1]; D={'1':5.0,'2':4.25}[W]
bpy.ops.wm.open_mainfile(filepath=R0+'bl/base.blend'); s=bpy.context.scene
map_mats(tint=(.44,.76,1.28),gain=.64); bg,b2,bolt=world(rot=.0,strength=.62); s.world.cycles.sampling_method='NONE'
key_=light('SUN','key',(0,0,50),(.50,.72,1.0),1.5,.02,target=(-14,-16,20)); key_.data.energy=1.15; V3=Vector
def put(n,act,src,p,yaw,sc=1.3,tilt=None,loop=False,k_tl=None,**k):
    h=Hero(n); h.root.scale=(sc,)*3; hero_mats(h,**k)
    if k_tl: m={o.name.split('.')[0]:o for o in h.mesh}; h.set_swap(('recall',),m['Object003'],m['Object002'])
    if n=='gord': h.bscale={'Dummy002':lambda t:.001,'Dummy003':lambda t:.001}
    bpy.context.view_layer.update(); h.lay_weapons(act,src[0][1],None if act=='dead' else ('Bip001 Prop1','Bip001 Prop2'))
    if act!='dead': h.tips=h.ends; h.flat={}; h.tiplow=.50 if W=='1' else .09
    h.bake(k_tl or [(0,act,src,0)+((loop,) if loop else ())],0,D,[(0,V3(p))],yaw if isinstance(yaw,list) else [(0,yaw)],tilt); return h
P=V3((-5.0,-5.2,0)); cm=cam()
def body(n,act,sec,x,y,yaw,**k): put(n,act,[(0,sec),(D,sec+.02)],P+V3((x,y,k.pop('z',0))),yaw,**k)
# one layout for both end shots, so nobody changes place between them
# (places solved in b/place.py: no body or weapon touches another one, the hero or his swords)
body('martis','dead',1.60,-3.68,-1.20,150,gain=1.7); body('gord','dead',1.5,1.84,.64,225,sc=1.3*1.6,gain=1.6)
body('sun','dead',1.50,-3.60,1.52,315,gain=1.25); body('sun','dead',1.47,-.56,2.24,315,gain=1.25); body('sun','dead',1.50,2.32,3.44,225,gain=1.25)
if W=='1':
    # catches his sword, swings it up and lays it on the shoulder
    put('lapu','city_action',[(0,4.14),(.45,4.36),(1.95,5.32),(2.97,6.55),(3.60,6.98),(D,7.8)],P,-14)
    az=[(0,-112),(2.7916,-88,'s'),(2.7918,-122,'l'),(D,-98,'s')]; el=[(0,34),(2.7916,24),(2.7918,7,'l'),(D,12)]; di=[(0,12.2),(.5,11.2,'O'),(2.7916,10.6),(2.7918,6.1,'l'),(D,5.3,'l')]; fv=[(0,52),(2.7916,52),(2.7918,46,'l'),(D,46)]; tg=lambda t:P+V3((-.35,.05,.95) if t<2.7917 else (.10,-.1,1.95)); rl=[(0,5),(2.7916,-3),(2.7918,-1,'l'),(D,3)]
    # (no name here: the last shot has it)
    gpos('fire',[(0,P+V3((-1.6,-1.8,2.6)))]); gkey('fire',[(0,2.2),(D,1.6)])
    cracks(P,-1.5,D+1,2.6,CYAN,3.4,rays=5,seed=5); FL=[]
    embers(P+V3((0,0,2)),(6,6,2.5),32,0,D,CYAN,2.4,'e1',r=(.005,.013)); embers(P+V3((0,0,2)),(4,4,2),24,0,D,GOLD,3.5,'e2',r=(.005,.012),seed=8,vz=.8)
else:
    # drives both swords into the ground and leans on them
    put('lapu','recall',[(0,1.02),(1.24,2.24),(D,2.50)],P,[(0,-14),(.45,-4)],k_tl=[(0,'city_action',[(0,7.478),(.6,7.60)],0),(.07,'recall',[(.07,1.46),(.40,1.50),(.93,1.935),(1.24,2.24),(D,2.50)],.33)])   # starts in the exact pose of the close-up's last frame
    az=[(0,-76),(D,-99)]; el=[(0,5),(D,7.5)]; di=[(0,8.8),(.9,9.6,'O'),(D,9.0)]; fv=[(0,61),(D,60)]; tg=lambda t:P+V3((.02,0,1.62)); rl=[(0,-4),(D,3)]
    text3d('UNDISPUTED.',P+V3((-.05,2.4,3.42)),(90,0,0),.86,(.10,.80,1.0),3.2,'CinzelDecorative-Black.ttf',extr=.04,tag='t1',keys=[(0,0),(.3,1),(D,1)])
    gpos('fire',[(0,P+V3((1.8,-2.2,2.4)))]); gkey('fire',[(0,2.6),(D,2.6)])
    PL=P+V3((.25,-.75,0)); cracks(PL,.93,D+1,3.0,GOLD,4.0,rays=8,seed=9); FL=[]
    shock(PL,.93,.50,.3,2.0,GOLD,3); sparks(PL+V3((0,0,.15)),.93,50,6,.5,seed=41)
    embers(P+V3((0,0,2)),(5,5,2.5),60,0,D,GOLD,3.8,'e2',r=(.005,.013),seed=8,vz=1.0); embers(P+V3((0,0,2)),(6,6,2.5),24,0,D,CYAN,2.2,'e1',r=(.005,.013))
gpos('cy',[(0,P+V3((-1.8,1.6,2.2)))]); gkey('cy',[(0,1.3),(D,1.3)])
bs=bolt.inputs['Scale']
for f in range(0,int(D*FPS)+2):
    t=f/FPS; v=1+sum((a-1)*math.exp(-(t-t0)/.10) for t0,a in FL if t>=t0)
    if W=='2': v=0   # no frozen lightning bolt in the last shot
    bs.default_value=v; bs.keyframe_insert('default_value',frame=f); key_.data.energy=1.15*(1+.45*(v-1)); key_.data.keyframe_insert('energy',frame=f)
for f in sorted(list(range(-2,int(D*FPS)+3))+([167.49,167.51] if W=='1' else [])):   # the camera changes between two frames, never inside one
    t=max(0,f/FPS); A,E,d=math.radians(pw(az,t)),math.radians(pw(el,t)),pw(di,t); g=tg(t); o=V3((math.sin(t*1.7),math.sin(t*2.3+1),math.sin(t*2.9+2)))*.04
    p=g+V3((math.cos(E)*math.cos(A),math.cos(E)*math.sin(A),math.sin(E)))*d+o; p.z=max(.35,p.z); look(cm,p,g,pw(rl,t)); cm.data.angle=math.radians(pw(fv,t))
    cm.keyframe_insert('location',frame=f); cm.keyframe_insert('rotation_quaternion',frame=f); cm.data.keyframe_insert('lens',frame=f)
fc=[c for c in fcs(cm) if c.data_path=='rotation_quaternion']
for i in range(1,len(fc[0].keyframe_points)):
    if sum(c.keyframe_points[i-1].co[1]*c.keyframe_points[i].co[1] for c in fc)<0:
        for c in fc: c.keyframe_points[i].co[1]*=-1
lin(cm); lin(cm.data); cull_embers(cm,D,3.2); s.frame_start=0; s.frame_end=int(D*FPS); fastcycles(); bpy.ops.wm.save_as_mainfile(filepath=R0+f'bl/pose{W}.blend'); print('SAVED',W)
