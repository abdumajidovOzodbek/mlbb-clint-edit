import bpy,sys
b,o,w,h,spp=sys.argv[1:6]; F=[int(round(float(x)*60)) for x in sys.argv[6].split(',')]
bpy.ops.wm.open_mainfile(filepath=b); s=bpy.context.scene; s.render.resolution_x=int(w); s.render.resolution_y=int(h); s.cycles.samples=int(spp); s.render.image_settings.file_format='JPEG'; s.render.threads_mode='FIXED'; s.render.threads=2
for f in F: s.frame_set(f); s.render.filepath=f'{o}_{f:04d}.jpg'; bpy.ops.render.render(write_still=True)
