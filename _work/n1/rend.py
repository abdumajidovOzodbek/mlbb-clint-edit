# rend.py blend outdir f0 f1 step w h spp den
import bpy,sys,os,time
b,out,f0,f1,st,w,h,spp,den=sys.argv[1:10]
bpy.ops.wm.open_mainfile(filepath=b); s=bpy.context.scene
s.render.resolution_x=int(w); s.render.resolution_y=int(h); s.cycles.samples=int(spp); s.cycles.use_denoising=den=='1'
if len(sys.argv)>10: s.render.threads_mode='FIXED'; s.render.threads=int(sys.argv[10])
exr=int(w)>=1600
s.render.image_settings.file_format='PNG' if exr else 'JPEG'
if exr: s.render.image_settings.color_mode='RGB'; s.render.image_settings.compression=20
else: s.render.image_settings.quality=92
os.makedirs(out,exist_ok=True)
for f in range(int(f0),int(f1),int(st)):
    p=f'{out}/{f:05d}.'+('png' if exr else 'jpg')
    if os.path.exists(p): continue
    t=time.time(); s.frame_set(f); s.render.filepath=p; bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-t,1),flush=True)
