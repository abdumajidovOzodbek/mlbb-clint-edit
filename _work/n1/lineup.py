import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *; from mats import *
ARM=len(sys.argv)>3; n=sys.argv[1]; acts=[a.split(':') for a in sys.argv[2].split(',')]
bpy.ops.wm.open_mainfile(filepath=R0+'bl/pose1.blend'); s=bpy.context.scene
for o in list(s.objects):
    if o.type in('MESH','EMPTY','ARMATURE','FONT','CURVE'): bpy.data.objects.remove(o)
h=Hero(n); h.arms={"R":lambda t:(90,20),"L":lambda t:(78,20)} if ARM else {}; hero_mats(h,gain=1.3); s.render.resolution_x=560; s.render.resolution_y=460; s.cycles.samples=3; s.render.image_settings.file_format='JPEG'
c=bpy.data.objects.new('cc',bpy.data.cameras.new('cc')); s.collection.objects.link(c); s.camera=c; c.data.lens=42; g=Vector((0,0,1.0)); c.location=(1.6,-5.4,2.1); c.rotation_mode='QUATERNION'; c.rotation_quaternion=(g-c.location).to_track_quat('-Z','Y')
print('KEYS',{k[0] for k in h.curves(acts[0][0])})
for k,(a,t) in enumerate(acts):
    P=h.pose([(0,a,[(0,float(t)),(9,float(t))],0)],1.0); h.arm.animation_data_clear()
    for b in h.arm.pose.bones: b.location,b.rotation_quaternion,b.scale=P[b.name]
    s.render.filepath=f'{R0}pv/lu_{n}_{k:02d}.jpg'; bpy.ops.render.render(write_still=True)
